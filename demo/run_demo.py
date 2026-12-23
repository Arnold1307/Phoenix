"""Vorführung: Alarm, Zuordnung zum Deploy, Schließen erst mit Lehren und Maßnahmen."""

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from phoenix import events, incident  # noqa: E402
from phoenix.cli import main  # noqa: E402

DEMO = ROOT / "out/demo"
LOG = DEMO / "events.jsonl"


def run(expected: int, at: str, *args) -> None:
    print("\n$ phoenix", *args, flush=True)
    code = main(["--folder", str(DEMO / "incidents"), "--events", str(LOG), "--at", f"2026-12-21T{at}:00+00:00",
                 *[str(arg) for arg in args]])
    if code != expected:
        sys.exit(f"Erwartet war Exit-Code {expected}, erhalten {code}")


shutil.rmtree(DEMO, ignore_errors=True)
DEMO.mkdir(parents=True)
events.append(LOG, events.build("release.deployed", {
    "release_id": "shop-backend@3.3.0", "environment": "production", "deployment_id": "demo-deployment",
    "commit_range": {"from": "a" * 40, "to": "b" * 40}, "image_digest": "sha256:" + "ab" * 32, "merged_tasks": []},
    key="demo", occurred_at="2026-12-21T13:40:00Z"))
alert = {"alerts": [{"status": "firing", "startsAt": f"2026-12-21T14:0{n}:00+00:00", "fingerprint": name,
                     "labels": {"alertname": name, "service": "shop-backend", "severity": "page"},
                     "annotations": {"summary": name}} for n, name in enumerate(("Nicht erreichbar", "Fehlerquote"))]}
(DEMO / "alert.json").write_text(json.dumps(alert), encoding="utf-8")

run(0, "14:02", "alert", DEMO / "alert.json", "--ic", "anna@example.org")
run(0, "14:20", "note", "INC-2026-1", "Rollback auf 3.2.0 gestartet", "--by", "anna@example.org")
run(0, "14:40", "status", "INC-2026-1", "RESOLVED", "--by", "anna@example.org", "--mitigation", "rollback")
run(1, "15:00", "status", "INC-2026-1", "CLOSED", "--by", "anna@example.org")

store = incident.Store(DEMO / "incidents")
item = store.load("INC-2026-1")
item["caused_by_deployment"] = "ja"
item["postmortem"].update(
    impact="40 Minuten keine Bestellungen möglich.",
    factors=["Zahlungsaufruf ohne Zeitgrenze", "Lasttest deckt den Storno-Weg nicht ab"],
    went_well=["Rollback in unter fünf Minuten"], lessons=["Jeder Fremdaufruf braucht eine Zeitgrenze"],
    actions=[{"text": "Zeitgrenze für Zahlungsaufrufe", "kind": "prevent", "owner": "team-shop", "due": "2027-01-10"}],
    follow_up_ideas=["Storno auch bei Ausfall der Zahlung annehmen"])
store.save(item)
run(0, "16:00", "status", "INC-2026-1", "CLOSED", "--by", "anna@example.org")
print((DEMO / "incidents/INC-2026-1.md").read_text(encoding="utf-8"))
print("Demo in Ordnung")
