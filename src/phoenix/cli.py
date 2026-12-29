"""Incidents als Dateien. Exit-Codes: 0 in Ordnung, 1 Befund oder abgelehnt, 2 Fehler."""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from phoenix import events, incident, intake, output


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="phoenix", description=__doc__)
    parser.add_argument("--folder", default=Path("incidents"), type=Path)
    parser.add_argument("--events", type=Path, help="Ereignisse an diese Datei anhängen und daraus lesen")
    parser.add_argument("--at", help="Zeitpunkt statt jetzt, mit Zeitzone")
    commands = parser.add_subparsers(dest="command", required=True)

    new = commands.add_parser("open", help="Incident eröffnen")
    new.add_argument("summary")
    new.add_argument("--service", required=True)
    new.add_argument("--severity", required=True, choices=incident.SEVERITIES)
    new.add_argument("--ic", required=True, help="leitende Person")
    new.add_argument("--environment", default="production")
    new.add_argument("--cra", action="store_true", help="Meldefristen nach Cyber Resilience Act mitführen")

    alert = commands.add_parser("alert", help="Alertmanager-JSON übernehmen")
    alert.add_argument("file", type=Path)
    alert.add_argument("--ic", required=True, help="Bereitschaft, z. B. aus sentinel oncall")

    note = commands.add_parser("note", help="Eintrag in die Zeitleiste")
    note.add_argument("id")
    note.add_argument("text")
    note.add_argument("--by", required=True)

    status = commands.add_parser("status", help="Status setzen")
    status.add_argument("id")
    status.add_argument("status", choices=incident.STATUS[1:])
    status.add_argument("--by", required=True)
    status.add_argument("--mitigation", choices=incident.MITIGATIONS)

    timeline = commands.add_parser("timeline", help="Zeitleiste aus Ereignissen füllen")
    timeline.add_argument("id")

    render = commands.add_parser("postmortem", help="Nachbetrachtung als Markdown schreiben")
    render.add_argument("id")

    commands.add_parser("list", help="alle Incidents mit offenen Punkten")
    commands.add_parser("check", help="rot, wenn Fristen verletzt sind")
    return parser


def _status(args, store, now) -> int:
    item = store.load(args.id)
    incident.set_status(item, args.status, now, args.by, args.mitigation)
    store.save(item)
    if args.status == "RESOLVED":
        events.append(args.events, output.resolved(item))
    if args.status == "CLOSED":
        (args.folder / f"{args.id}.md").write_text(output.markdown(item), encoding="utf-8", newline="\n")
        events.append(args.events, *output.closed(item))
    print(f"{args.id}: {args.status}")
    return 0


def _overview(args, store, now) -> int:
    count = 0
    for item in store.all():
        notes = incident.reminders(item, now)
        count += len(notes)
        if args.command == "list" or notes:
            print(f"{item['id']:14}{item['severity']:4}{item['status']:15}{item['service']:18}{item['summary']}")
        for text in notes:
            print(f"{'':14}! {text}")
    print(f"{count} offene Fristen")
    return 1 if args.command == "check" and count else 0


def _log(path: Path | None) -> list[dict]:
    return events.read(path) if path and path.is_file() else []


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    store = incident.Store(args.folder)
    try:
        now = incident.moment(args.at) if args.at else datetime.now(timezone.utc)
        if args.command == "open":
            item = incident.open_incident(store, args.service, args.severity, args.summary, args.ic, now,
                                          args.environment)
            if args.cra:
                item["cra"] = {"aware_at": item["started_at"], "early_warning_sent_at": None,
                               "notification_sent_at": None}
            intake.enrich(item, _log(args.events))
            print(store.save(item))
            events.append(args.events, output.opened(item))
        elif args.command == "alert":
            data = json.loads(args.file.read_text(encoding="utf-8"))
            for item, created in intake.alerts(store, data, args.ic):
                intake.enrich(item, _log(args.events))
                store.save(item)
                if created:
                    events.append(args.events, output.opened(item))
                print(f"{item['id']}: {'eröffnet' if created else 'ergänzt'} ({item['service']})")
        elif args.command == "status":
            return _status(args, store, now)
        elif args.command in ("list", "check"):
            return _overview(args, store, now)
        else:
            item = store.load(args.id)
            if args.command == "note":
                incident.add(item, now, args.by, args.text)
            elif args.command == "timeline":
                if not args.events:
                    raise ValueError("timeline braucht --events")
                print(f"{intake.enrich(item, _log(args.events))} neue Einträge")
            else:
                target = args.folder / f"{args.id}.md"
                target.write_text(output.markdown(item), encoding="utf-8", newline="\n")
                print(target)
                for text in incident.open_points(item):
                    print(f"  fehlt noch: {text}")
            store.save(item)
        return 0
    except incident.RuleError as error:
        print(f"Abgelehnt: {error}", file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError) as error:
        print(f"Fehler: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
