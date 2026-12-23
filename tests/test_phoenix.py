import json
from datetime import datetime, timedelta, timezone

import pytest

from phoenix import events, incident, intake, output
from phoenix.cli import main

START = datetime(2026, 12, 21, 14, tzinfo=timezone.utc)


@pytest.fixture
def store(tmp_path):
    return incident.Store(tmp_path / "incidents")


def make(store, severity="S2", **changes):
    item = incident.open_incident(store, "shop", severity, "Kasse tot", "anna", START)
    item.update(changes)
    store.save(item)
    return item


def alert(minute=0, name="Down", service="shop", severity="page", status="firing", **extra):
    at = (START + timedelta(minutes=minute)).isoformat()
    return {"status": status, "startsAt": at, "endsAt": (START + timedelta(minutes=minute + 5)).isoformat(),
            "labels": {"alertname": name, "service": service, "severity": severity}, "fingerprint": name, **extra}


def deploy(minute, service="shop", environment="production"):
    at = incident.stamp(START + timedelta(minutes=minute))
    return events.build("release.deployed", {"release_id": f"{service}@3.3.0", "environment": environment,
                                             "deployment_id": f"d{minute}"}, key=f"{minute}{service}", occurred_at=at)


def complete(item):
    item["postmortem"].update(
        impact="40 Minuten keine Bestellungen", factors=["Timeout zu lang"], lessons=["Timeouts begrenzen"],
        actions=[{"text": "Timeout setzen", "owner": "team-shop", "due": "2027-01-10", "kind": "prevent"}])


def test_ak1_page_alert_opens_one_incident_with_the_person_on_call(store):
    [(item, created)] = intake.alerts(store, {"alerts": [alert()]}, "anna")
    assert created and (item["id"], item["status"], item["ic"]) == ("INC-2026-1", "TRIGGERED", "anna")


def test_ak2_three_alerts_of_a_service_become_one_incident(store):
    data = {"alerts": [alert(0, "A"), alert(5, "B"), alert(10, "C")]}
    intake.alerts(store, data, "anna")
    [item] = store.all()
    assert sum(entry["source"] == "alert" for entry in item["timeline"]) == 3
    assert intake.alerts(store, data, "anna") == []  # erneut zugestellt


def test_late_alert_or_other_service_opens_a_new_incident(store):
    intake.alerts(store, {"alerts": [alert(0), alert(0, service="lager"), alert(90, "Spät")]}, "anna")
    assert len(store.all()) == 3


@pytest.mark.parametrize("changes", [{"severity": "ticket"}, {"status": "resolved"}])
def test_tickets_and_all_clears_do_not_open_incidents(store, changes):
    assert intake.alerts(store, {"alerts": [alert(**changes)]}, "anna") == []


def test_all_clear_is_added_to_the_open_incident(store):
    intake.alerts(store, {"alerts": [alert()]}, "anna")
    intake.alerts(store, {"alerts": [alert(status="resolved")]}, "anna")
    [item] = store.all()
    assert item["timeline"][-1]["text"].startswith("Entwarnung")


def test_ak7_last_deploy_before_the_start_is_suspected_only(store):
    item = make(store)
    log = [deploy(-300), deploy(-20), deploy(5), deploy(-10, "lager"), deploy(-5, environment="staging")]
    assert intake.enrich(item, log) == 3
    assert intake.enrich(item, log) == 0
    assert item["suspected_deployment"]["deployment_id"] == "d-20"
    assert item["suspected_deployment"]["state"] == "vermutet"
    assert item["caused_by_deployment"] == "unklar"


@pytest.mark.parametrize("person", ["helper[bot]", "agent-coder", "svc_deploy", ""])
def test_only_people_lead_incidents(store, person):
    with pytest.raises(incident.RuleError):
        incident.open_incident(store, "shop", "S2", "x", person, START)


def resolve(item):
    incident.set_status(item, "RESOLVED", START + timedelta(minutes=40), "anna", "rollback")


def test_ak4_closing_without_postmortem_names_the_gaps(store):
    item = make(store)
    resolve(item)
    with pytest.raises(incident.RuleError, match="Faktoren.*Lehren.*Auswirkung.*Maßnahmen"):
        incident.set_status(item, "CLOSED", START, "anna")
    complete(item)
    item["postmortem"]["actions"][0]["owner"] = ""
    with pytest.raises(incident.RuleError, match="Maßnahme 1: owner"):
        incident.set_status(item, "CLOSED", START, "anna")
    complete(item)
    incident.set_status(item, "CLOSED", START, "anna")
    assert item["status"] == "CLOSED"


def test_small_incidents_need_less(store):
    item = make(store, "S4")
    item["postmortem"].update(factors=["Tippfehler"], lessons=["Prüfen"])
    assert incident.open_points(item) == []


def test_status_order(store):
    item = make(store)
    incident.set_status(item, "MITIGATED", START, "anna")
    incident.set_status(item, "INVESTIGATING", START, "anna")
    with pytest.raises(incident.RuleError):
        incident.set_status(item, "ACKNOWLEDGED", START, "anna")
    with pytest.raises(incident.RuleError, match="mitigation"):
        incident.set_status(item, "RESOLVED", START, "anna")


def test_postmortem_is_due_after_five_workdays(store):
    item = make(store)  # Montag, 21.12.2026
    resolve(item)
    assert incident.reminders(item, datetime(2026, 12, 28, 12, tzinfo=timezone.utc)) == []
    assert incident.reminders(item, datetime(2026, 12, 29, 12, tzinfo=timezone.utc)) == [
        "Nachbetrachtung überfällig seit 2026-12-28"]


def test_s1_needs_a_status_update_every_30_minutes(store):
    item = make(store, "S1")
    assert incident.reminders(item, START + timedelta(minutes=30)) == []
    assert "Statusmeldung" in incident.reminders(item, START + timedelta(minutes=31))[0]


def test_ak11_cra_deadlines(store):
    item = make(store, cra={"aware_at": incident.stamp(START), "early_warning_sent_at": None})
    texts = incident.reminders(item, START + timedelta(hours=25))
    assert texts == ["CRA-Meldung 24 h ÜBERFÄLLIG: 2026-12-22T14:00:00Z", "CRA-Meldung 72 h fällig: 2026-12-24T14:00:00Z"]


@pytest.mark.parametrize("answer, expected", [("ja", True), ("nein", False), ("unklar", None)])
def test_closed_event_follows_the_contract(store, answer, expected):
    item = make(store, caused_by_deployment=answer)
    resolve(item)
    complete(item)
    closed, published = output.closed(item)
    assert closed["payload"]["severity"] == "P2"
    assert closed["payload"].get("caused_by_deployment") is expected
    assert closed["payload"]["lehren"] == ["Timeouts begrenzen"]
    assert output.closed(item)[0]["event_id"] == closed["event_id"]
    assert "owner" not in json.dumps(published)


def test_markdown_escapes_table_cells(store):
    item = make(store)
    incident.add(item, START, "anna", "a | b\nc")
    assert "a \\| b c" in output.markdown(item)


def test_cli_full_cycle(tmp_path):
    base = ["--folder", str(tmp_path / "i"), "--events", str(tmp_path / "e.jsonl")]
    assert main([*base, "open", "Kasse tot", "--service", "shop", "--severity", "S3", "--ic", "anna"]) == 0
    [item] = incident.Store(tmp_path / "i").all()
    assert main([*base, "note", item["id"], "Neustart", "--by", "anna"]) == 0
    assert main([*base, "status", item["id"], "RESOLVED", "--by", "anna", "--mitigation", "fix"]) == 0
    assert main([*base, "status", item["id"], "CLOSED", "--by", "anna"]) == 1
    assert main([*base, "check"]) == 0
    assert main([*base, "postmortem", "../boese"]) == 2
    assert [e["event_type"] for e in events.read(tmp_path / "e.jsonl")] == ["incident.opened", "incident.resolved"]
