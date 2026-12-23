"""Ein Incident ist eine YAML-Datei im Repo. Hier stehen die fachlichen Regeln."""

import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import yaml

STATUS = ("TRIGGERED", "ACKNOWLEDGED", "INVESTIGATING", "MITIGATED", "RESOLVED", "CLOSED")
SEVERITIES = ("S1", "S2", "S3", "S4")
KINDS = ("prevent", "detect", "mitigate")
MITIGATIONS = ("rollback", "fix", "config", "other")
MERGE_WINDOW = timedelta(minutes=30)
FILE = re.compile(r"INC-(\d{4})-(\d+)\.yaml")
NOT_HUMAN = re.compile(r"\[bot\]$|^(?:agent|bot|service|svc)[-_:]", re.IGNORECASE)
TODO = "TODO"


class RuleError(ValueError):
    """Der Schritt ist fachlich nicht erlaubt."""


def stamp(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def moment(text) -> datetime:
    value = text if isinstance(text, datetime) else datetime.fromisoformat(str(text))
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


def human(person: str) -> str:
    if not person or NOT_HUMAN.search(person):
        raise RuleError(f"{person or 'Niemand'} kann nicht leiten: Incidents leitet ein Mensch")
    return person


@dataclass
class Store:
    folder: Path

    def path(self, incident_id: str) -> Path:
        if not FILE.fullmatch(f"{incident_id}.yaml"):
            raise ValueError(f"{incident_id} ist keine Incident-Kennung (INC-<jahr>-<nr>)")
        return self.folder / f"{incident_id}.yaml"

    def load(self, incident_id: str) -> dict:
        return yaml.safe_load(self.path(incident_id).read_text(encoding="utf-8"))

    def save(self, incident: dict) -> Path:
        self.folder.mkdir(parents=True, exist_ok=True)
        path = self.path(incident["id"])
        path.write_text(yaml.safe_dump(incident, sort_keys=False, allow_unicode=True, width=110),
                        encoding="utf-8", newline="\n")
        return path

    def all(self) -> list[dict]:
        paths = [p for p in self.folder.glob("INC-*.yaml") if FILE.fullmatch(p.name)]
        key = lambda p: tuple(int(n) for n in FILE.fullmatch(p.name).groups())  # noqa: E731
        return [yaml.safe_load(p.read_text(encoding="utf-8")) for p in sorted(paths, key=key)]

    def next_id(self, year: int) -> str:
        numbers = [int(m[2]) for p in self.folder.glob("INC-*.yaml") if (m := FILE.fullmatch(p.name))
                   and int(m[1]) == year]
        return f"INC-{year}-{max(numbers, default=0) + 1}"


def add(incident: dict, at: datetime, source: str, text: str, key: str | None = None) -> bool:
    """Zeitleiste ergänzen. Derselbe Schlüssel landet nie zweimal darin."""
    if key and any(item.get("key") == key for item in incident["timeline"]):
        return False
    incident["timeline"].append({"at": stamp(at), "source": source, "text": text, **({"key": key} if key else {})})
    incident["timeline"].sort(key=lambda item: item["at"])
    return True


def open_incident(store: Store, service: str, severity: str, summary: str, ic: str, at: datetime,
                  environment: str = "production", source: str = "manual") -> dict:
    if severity not in SEVERITIES:
        raise RuleError(f"Schwere {severity} gibt es nicht")
    incident = {
        "id": store.next_id(at.year), "service": service, "environment": environment, "severity": severity,
        "status": "TRIGGERED", "summary": summary, "ic": human(ic), "source": source, "started_at": stamp(at),
        "resolved_at": None, "mitigation": None, "suspected_deployment": None, "caused_by_deployment": "unklar",
        "spec_ref": None, "timeline": [],
        "postmortem": {"impact": TODO, "factors": [], "went_well": [], "lessons": [], "actions": [],
                       "follow_up_ideas": []},
    }
    add(incident, at, "phoenix", f"Eröffnet: {summary}")
    return incident


def set_status(incident: dict, status: str, at: datetime, by: str, mitigation: str | None = None) -> None:
    current, wanted = STATUS.index(incident["status"]), STATUS.index(status)
    back_to_work = incident["status"] == "MITIGATED" and status == "INVESTIGATING"
    if wanted <= current and not back_to_work:
        raise RuleError(f"Von {incident['status']} geht es nicht zu {status}")
    if status == "CLOSED":
        if missing := open_points(incident):
            raise RuleError("Schließen geht noch nicht, es fehlt: " + "; ".join(missing))
        if incident["status"] != "RESOLVED":
            raise RuleError("Erst RESOLVED, dann CLOSED")
    if status == "RESOLVED":
        if mitigation not in MITIGATIONS:
            raise RuleError(f"RESOLVED braucht --mitigation ({', '.join(MITIGATIONS)})")
        incident["resolved_at"], incident["mitigation"] = stamp(at), mitigation
    incident["status"] = status
    add(incident, at, human(by), f"Status {status}")


def _blank(value) -> bool:
    return not value or TODO in str(value)


def open_points(incident: dict) -> list[str]:
    """Was der Nachbetrachtung fehlt. Bei S1 und S2 mehr als bei S3 und S4."""
    post, missing = incident["postmortem"], []
    required = {"factors": "beitragende Faktoren", "lessons": "Lehren"}
    if incident["severity"] in ("S1", "S2"):
        required |= {"impact": "Auswirkung", "actions": "Maßnahmen"}
    missing += [label for key, label in required.items() if _blank(post.get(key))]
    for number, action in enumerate(post.get("actions") or [], 1):
        gaps = [key for key in ("text", "owner", "due") if _blank(action.get(key))]
        if action.get("kind") not in KINDS:
            gaps.append(f"kind ({'/'.join(KINDS)})")
        if gaps:
            missing.append(f"Maßnahme {number}: {', '.join(gaps)}")
    if incident.get("suspected_deployment") and incident["caused_by_deployment"] not in ("ja", "nein", "unklar"):
        missing.append("caused_by_deployment muss ja, nein oder unklar sein")
    return missing


def workdays_after(start: date, days: int) -> date:
    current = start
    while days:
        current += timedelta(days=1)
        days -= current.weekday() < 5
    return current


def reminders(incident: dict, now: datetime) -> list[str]:
    found = []
    if incident["status"] == "CLOSED":
        for action in incident["postmortem"]["actions"]:
            due = action["due"] if isinstance(action["due"], date) else date.fromisoformat(str(action["due"]))
            if not action.get("done") and due < now.date():
                found.append(f"Maßnahme überfällig seit {due}: {action['text']} ({action['owner']})")
        return found
    if incident["severity"] in ("S1", "S2") and incident["status"] == "RESOLVED":
        due = workdays_after(moment(incident["resolved_at"]).date(), 5)
        if now.date() > due:
            found.append(f"Nachbetrachtung überfällig seit {due}")
    if incident["severity"] == "S1" and incident["status"] not in ("RESOLVED", "CLOSED"):
        last = max(moment(item["at"]) for item in incident["timeline"])
        if now - last > timedelta(minutes=30):
            found.append("S1 seit über 30 Minuten ohne Eintrag, Statusmeldung fällig")
    for name, hours in (("early_warning", 24), ("notification", 72)):
        cra = incident.get("cra")
        if cra and not cra.get(f"{name}_sent_at"):
            due = moment(cra["aware_at"]) + timedelta(hours=hours)
            word = "ÜBERFÄLLIG" if now > due else "fällig"
            found.append(f"CRA-Meldung {hours} h {word}: {stamp(due)}")
    return found
