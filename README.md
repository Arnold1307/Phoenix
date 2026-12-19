# Phoenix – Incidents, Nachbetrachtung und Lernen

> **Status: Entwurf.** Die Specs warten auf Freigabe; dieses Repository enthält noch keinen Code. Phoenix ist Phase 11 der SDLC-Kette.

> **Lokale Testkonten:** Nicht anwendbar, da es noch keine ausfuehrbare Anwendung
> gibt. Es gibt keine Login-Seite und daher keinen authentifizierten UI-Screenshot;
> Incident-Beispiele entstehen erst mit der geplanten Implementierung.
> [Lokaler Testdaten- und Funktionsumfang](docs/local-demo.md).

Phoenix soll Vorfälle mit Schweregrad, verantwortlicher Person, Zeitleiste und Deploy-Bezug führen. Schuldfreie Nachbetrachtungen und Maßnahmen speisen die Kette mit Lehren. Sentinel alarmiert; Slipway deployt und rollt zurück.

![Geplanter Phoenix-Ablauf](docs/overview.svg)

## Geplanter Umfang

- Alarme, aktiv ausgenutzte Schwachstellen und manuell eröffnete Incidents bearbeiten.
- Zeitleiste, Nachbetrachtung und Maßnahmen mit ACTOR-Aufgaben verbinden.
- Den Abschluss mit Receipt an den vorhandenen company-mcp-Empfänger übergeben; dieser erzeugt `incident.closed`.

Geplant sind Spring Boot 4.1, Java 25, React 19 und PostgreSQL 17. Der company-mcp-Abschluss-Empfänger existiert laut Specs bereits; Phoenix als Quelle und die Übernahme des Alarmempfangs sind noch geplant.

## Einstieg und Dokumentation

- [Einführung und Onboarding](INTRODUCTION.md)
- [Vision und Abgrenzung](specs/01-vision-und-abgrenzung.md)
- [Anforderungen und Akzeptanzkriterien](specs/02-anforderungen.md)
- [Schnittstellen und Ereignisse](specs/03-schnittstellen-und-ereignisse.md)
- [Architektur und Umsetzungsplan](specs/04-architektur-und-plan.md)

## Engineering-Leitfaden und Agenten

- [Engineering- und Spezifikationsleitfaden](docs/engineering-guide.md)
- [Agent-Anweisungen](AGENTS.md)
- [Skills](.agents/skills/) und [Agents](.agents/agents/)
