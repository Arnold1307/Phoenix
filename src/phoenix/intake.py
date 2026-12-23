"""Alarme und Ereignisse einlesen: Incidents eröffnen, Zeitleiste füllen, Deploy zuordnen."""

from datetime import datetime

from phoenix.incident import MERGE_WINDOW, Store, add, moment, open_incident

SEVERITY = {"page": "S2", "critical": "S2", "S1": "S1"}
TEXT = {
    "release.deployed": lambda p: f"Deploy {p['release_id']} nach {p['environment']}",
    "release.rolled_back": lambda p: f"Rollback {p['release_id']}: {p['reason']}",
    "release.blocked": lambda p: f"Deploy {p['release_id']} blockiert ({', '.join(p['failed_rules'])})",
    "slo.budget_exhausted": lambda p: f"Fehlerbudget erschöpft: {p['slo_id']}",
    "vulnerability.detected": lambda p: f"Schwachstelle {p['vuln_id']} ({p['severity']})",
}


def alerts(store: Store, data: dict, ic: str) -> list[tuple[dict, bool]]:
    """Alertmanager-Webhook. Alarme desselben Dienstes landen im selben offenen Incident."""
    touched: dict[str, tuple[dict, bool]] = {}
    for alert in sorted(data.get("alerts") or [], key=lambda a: a["startsAt"]):
        labels = alert["labels"]
        service, at = labels.get("service", "unbekannt"), moment(alert["startsAt"])
        name = (alert.get("annotations") or {}).get("summary") or labels.get("alertname", "Alarm")
        resolved = alert.get("status") == "resolved"
        key = f"{alert.get('fingerprint') or labels.get('alertname')}|{alert['startsAt']}"
        candidates = [t[0] for t in touched.values()] + [i for i in store.all() if i["id"] not in touched]
        target = next((i for i in candidates if i["service"] == service
                       and (any(item.get("key") == f"{key}|firing" for item in i["timeline"])
                            or i["status"] not in ("RESOLVED", "CLOSED") and _near(i, at))), None)
        created = target is None
        if created:
            if resolved or labels.get("severity") not in SEVERITY:
                continue  # Entwarnungen und Tickets eröffnen keinen Incident
            target = open_incident(store, service, SEVERITY[labels["severity"]], name, ic, at,
                                   labels.get("environment", "production"), "alert")
        changed = add(target, at, "alert", f"Alarm: {name}", f"{key}|firing")
        if resolved:
            changed |= add(target, moment(alert["endsAt"]), "alert", f"Entwarnung: {name}", f"{key}|resolved")
        if created or changed:
            store.save(target)
            touched[target["id"]] = (target, created or touched.get(target["id"], (None, False))[1])
    return list(touched.values())


def _near(incident: dict, at: datetime) -> bool:
    times = [moment(item["at"]) for item in incident["timeline"]]
    return min(times) - MERGE_WINDOW <= at <= max(times) + MERGE_WINDOW


def _service(payload: dict) -> str | None:
    return payload.get("service") or (payload.get("release_id") or "").partition("@")[0] or None


def enrich(incident: dict, log: list[dict]) -> int:
    """Ereignisse des Dienstes ab 24 Stunden vor Beginn in die Zeitleiste übernehmen."""
    start = moment(incident["started_at"])
    end = moment(incident["resolved_at"]) if incident["resolved_at"] else None
    count, last = 0, None
    for event in sorted(log, key=lambda e: e["occurred_at"]):
        payload, at = event["payload"], moment(event["occurred_at"])
        if event["event_type"] not in TEXT or _service(payload) != incident["service"]:
            continue
        if payload.get("environment", incident["environment"]) != incident["environment"]:
            continue
        if event["event_type"] == "release.deployed" and at <= start:
            last = {"deployment_id": payload.get("deployment_id"), "release_id": payload["release_id"],
                    "at": event["occurred_at"], "state": "vermutet"}
        if (start - at).total_seconds() <= 86400 and (end is None or at <= end):
            count += add(incident, at, event["source"]["system"], TEXT[event["event_type"]](payload), event["event_id"])
    if last and incident["caused_by_deployment"] == "unklar":
        incident["suspected_deployment"] = last
    return count
