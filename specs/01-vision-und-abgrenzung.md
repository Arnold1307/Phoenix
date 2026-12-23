# Phoenix 01: Vision und Abgrenzung

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

Status: Entwurf · 12.12.2026 · Löst WS-10 ab (A-1 bis A-7); übernimmt WS-12 A-14 (Incident-Runbook)

## Problem

1. **Kein Incident-Prozess.** `PROJEKTSTATUS.md` und WS-10 stellen fest: Es gibt weder Schweregrade noch Rollen noch eine Nachbetrachtung. Alarme landen seit dem 02.12. im Ereignisspeicher von company-mcp, aber niemand führt den Vorfall.
2. **Werkzeugwahl offen und Markt verschoben.** WS-10 T1 wollte einen Adapter für Flightdeck, Jira Service Management, Opsgenie oder PagerDuty. Flightdeck ist gelöscht, Opsgenie geht in Jira Service Management auf, PagerDuty entfernt seine Postmortem-Funktion zum 30.01.2026, Netflix Dispatch ist seit 03.09.2025 archiviert, Grafana OnCall OSS seit 24.03.2026.
3. **Rückkanal ohne Anfang.** WS-10 beschreibt, was nach `incident.closed` passiert. Woher dieses Ereignis mit Ursache, Lehren und Spec-Bezug kommen soll, bleibt offen.
4. **Keine Verbindung zum Deploy.** Ohne Verknüpfung Incident ↔ Deployment kann Tidemark weder Änderungsfehlerrate noch Wiederherstellungszeit berechnen.

## Ziel

Jeder Vorfall wird an einem Ort mit Schwere, Leitung, Zeitleiste und Deploy-Bezug geführt. Jeder Vorfall ab Schwere 2 endet mit einer schuldfreien Nachbetrachtung binnen fünf Arbeitstagen. Lehren und Maßnahmen fließen nachweisbar in Regeln, Lerninhalte, Specs, Aufgaben und neue Ideen zurück.

## Nutzer und Rollen

| Rolle | Tut |
|---|---|
| Incident Commander (IC) | leitet, setzt Schwere und Status, schließt |
| Kommunikation (optional) | Statusmeldungen |
| Beteiligte (Bereitschaft, DEV) | Notizen, Maßnahmen |
| Dienstbesitzer | Nachbetrachtung verantworten |
| Auditor | liest |

## Schweregrade (Vorschlag)

| Stufe | Bedeutung | Nachbetrachtung |
|---|---|---|
| S1 | Ausfall eines Kernablaufs für alle oder Datenverlust/-abfluss; aktiv ausgenutzte Lücke in `production` | Pflicht, 5 Arbeitstage |
| S2 | erhebliche Einschränkung, SLO-Budget schnell verbrannt | Pflicht, 5 Arbeitstage |
| S3 | begrenzte Einschränkung, Umgehung vorhanden | optional |
| S4 | kein Nutzereffekt (z. B. Probe ausgefallen) | nein |

## Abgrenzung

| Nachbar | Grenze |
|---|---|
| Sentinel | Sentinel erkennt und benachrichtigt die Bereitschaft. Phoenix führt den Vorfall. Ein quittierter Alarm ist noch kein Incident; ein Page-Alarm eröffnet aber automatisch einen Incident-Entwurf. |
| Slipway | Slipway rollt aus und zurück. Phoenix verlinkt die Deploys und kann einen Rollback nur empfehlen (Link zur Slipway-Aktion). |
| Aegis | Aegis meldet Schwachstellen; aktiv ausgenutzte eröffnen einen Incident. |
| company-mcp | **Der WS-10-Empfänger ist dort bereits gebaut** (`POST /api/v1/incidents/closed`, `IncidentClosedMapper`, `IncidentFeedbackService`, `SpecCandidateResolver`, Commit `ad9aa80`/`651dffb`): idempotente Annahme, Spec-Kandidaten aus dem Nachweis, menschliche Bestätigung (`POST /api/v1/incidents/{id}/confirm-spec`), genau ein Regelvorschlag, Weiterleitung an ai-learning und SpecLab. Es fehlt die **Quelle** – das ist Phoenix. Phoenix liefert `incident.closed` dorthin und baut den Rückkanal nicht nach. |
| ai-learning | erzeugt Lerneinheit-Entwürfe aus `postmortem.published`. |
| ACTOR | Maßnahmen werden ACTOR-Aufgaben (Übergabe mit Receipt). Phoenix zeigt deren Status. |
| Tidemark | berechnet MTTR, Änderungsfehlerrate, Nacharbeitsquote aus `incident.*` und `release.*`. |
| company-brain | indiziert veröffentlichte Nachbetrachtungen als Wissen. |

## Recherche: Stand der Praxis

| Praxis / Werkzeug | Erkenntnis | Übernahme |
|---|---|---|
| Google SRE / Atlassian Handbook | Schuldfreie Nachbetrachtung für jede Schwere ≥ 2; schriftlicher Bericht; Maßnahmen mit Besitzer und Frist | Ja |
| Netflix Dispatch (archiviert) | Orchestrierung über bestehende Werkzeuge (Ticket, Chat, Bereitschaft) mit Plug-ins | Idee übernehmen: Phoenix verbindet, ersetzt keine Werkzeuge; Code nicht verwenden (archiviert) |
| incident.io, FireHydrant, Rootly (SaaS) | Zeitleiste automatisch, Rollen, Statusseite, Nachbetrachtung mit KI-Entwurf | Funktionsumfang als Vorbild; nicht einkaufen (Daten außer Haus, kein `sdlc-event/v1`) |
| Apache DevLake | Incident wird dem letzten Deploy davor zugeordnet (pro Dienst) | Ja, Standardzuordnung, vom IC korrigierbar |
| Pragmatic Engineer – Incident Review | Fokus auf systemische Ursachen und Lernen, nicht auf Schuld | Vorlage ohne „Verursacher“-Feld |

Quellen: [Atlassian – Postmortems](https://www.atlassian.com/incident-management/handbook/postmortems), [Netflix Dispatch (archiviert)](https://github.com/Netflix/dispatch), [incident.io – Best Practices 2026](https://incident.io/blog/incident-management-best-practices-2026), [Pragmatic Engineer – Postmortem best practices](https://blog.pragmaticengineer.com/postmortem-best-practices/), [Apache DevLake – DORA](https://devlake.apache.org/docs/DORA).

## Nicht-Ziele

- Keine Bereitschaftsplanung und Alarmierung (Sentinel).
- Keine öffentliche Statusseite in M1–M3.
- Keine automatische Veröffentlichung von Regeln oder Lerninhalten (WS-10 Nicht-Ziel bleibt).
- Kein Ersatz für ein IT-Service-Management (ITIL-Problem-/Change-Management).
