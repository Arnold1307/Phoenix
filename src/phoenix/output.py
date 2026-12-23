"""Nachbetrachtung als Markdown und Ereignisse für den Rest der Kette."""

from phoenix import events
from phoenix.incident import moment

PRIORITY = {"S1": "P1", "S2": "P2", "S3": "P3", "S4": "P4"}


def duration(incident: dict) -> str:
    if not incident["resolved_at"]:
        return "läuft noch"
    minutes = int((moment(incident["resolved_at"]) - moment(incident["started_at"])).total_seconds() // 60)
    return f"{minutes // 60} h {minutes % 60} min" if minutes >= 60 else f"{minutes} min"


def _bullets(items: list) -> list[str]:
    return [f"- {item}" for item in items] or ["- (offen)"]


def _cell(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def markdown(incident: dict) -> str:
    post, deployment = incident["postmortem"], incident["suspected_deployment"]
    lines = [
        f"# {incident['id']}: {incident['summary']}", "",
        f"Dienst `{incident['service']}` ({incident['environment']}) · {incident['severity']} · {incident['status']} · "
        f"Dauer {duration(incident)} · Leitung {incident['ic']}", "",
        "Diese Nachbetrachtung sucht Ursachen im System, nicht bei Personen.", "",
        "## Auswirkung", "", str(post["impact"]), "",
        "## Zeitleiste (UTC)", "", "| Zeit | Quelle | Ereignis |", "|---|---|---|",
        *[f"| {t['at'][:16].replace('T', ' ')} | {_cell(t['source'])} | {_cell(t['text'])} |"
          for t in incident["timeline"]], "",
        "## Beitragende Faktoren", "", *_bullets(post["factors"]), "",
    ]
    if deployment:
        lines += [f"Letzter Deploy davor: `{deployment['release_id']}` um {deployment['at']}. "
                  f"Auslöser: {incident['caused_by_deployment']}.", ""]
    lines += ["## Was gut lief", "", *_bullets(post["went_well"]), "", "## Lehren", "", *_bullets(post["lessons"]), "",
              "## Maßnahmen", "", "| Maßnahme | Art | Besitzer | Frist | Stand |", "|---|---|---|---|---|",
              *[f"| {_cell(a.get('text'))} | {a.get('kind')} | {_cell(a.get('owner'))} | {a.get('due')} | "
                f"{'erledigt' if a.get('done') else 'offen'} |" for a in post["actions"]], ""]
    if post["follow_up_ideas"]:
        lines += ["## Folgeideen", "", *_bullets(post["follow_up_ideas"]), ""]
    return "\n".join(lines)


def opened(incident: dict) -> dict:
    payload = {"incident_id": incident["id"], "severity": PRIORITY[incident["severity"]],
               "service": incident["service"], "environment": incident["environment"],
               "started_at": incident["started_at"], "source": incident["source"]}
    if (incident["suspected_deployment"] or {}).get("deployment_id"):
        payload["suspected_deployment_id"] = incident["suspected_deployment"]["deployment_id"]
    return events.build("incident.opened", payload, key=f"{incident['id']}|{incident['started_at']}",
                        occurred_at=incident["started_at"])


def resolved(incident: dict) -> dict:
    return events.build("incident.resolved", {
        "incident_id": incident["id"], "resolved_at": incident["resolved_at"], "mitigation": incident["mitigation"],
    }, key=f"{incident['id']}|{incident['resolved_at']}", occurred_at=incident["resolved_at"])


def closed(incident: dict) -> list[dict]:
    post, deployment = incident["postmortem"], incident["suspected_deployment"] or {}
    payload = {"incident_id": incident["id"], "severity": PRIORITY[incident["severity"]],
               "summary": incident["summary"], "ursache": "; ".join(post["factors"]), "lehren": post["lessons"],
               "betroffener_dienst": incident["service"], "behebung": incident["mitigation"]}
    if incident["caused_by_deployment"] in ("ja", "nein"):
        payload["caused_by_deployment"] = incident["caused_by_deployment"] == "ja"
    optional = {"spec_ref": incident["spec_ref"], "follow_up_ideas": post["follow_up_ideas"],
                "release_id": deployment.get("release_id"), "deployment_id": deployment.get("deployment_id")}
    payload |= {key: value for key, value in optional.items() if value}
    lessons = {"incident_id": incident["id"], "url": f"incidents/{incident['id']}.md", "lessons": post["lessons"],
               "contributing_factors": post["factors"],
               "action_items": [{"text": a["text"], "kind": a["kind"], "due": str(a["due"])} for a in post["actions"]]}
    return [events.build("incident.closed", payload, key=incident["id"]),
            events.build("postmortem.published", lessons, key=incident["id"])]
