# Phoenix – Incidents, Nachbetrachtung und Lernen

> **Name:** Phönix: aus jedem Vorfall entsteht etwas Stärkeres (Lehren, Folgeideen). (Arbeitstitel bis 12.12.2026: Einsatz)

> Status: **Entwurf** (Specs zur Freigabe, kein Code) · Phase 11 der SDLC-Kette · Angelegt 12.12.2026 · Herkunft: WS-10, WS-12 A-14 · Entscheidung: `sdlc-plattform/adr/ADR-005-phasenprojekte.md`

## In einfachen Worten

Wenn in Produktion etwas schiefgeht, ist Phoenix der Ort, an dem der Vorfall geführt wird. Phoenix legt fest, wie schwer der Vorfall ist, wer ihn leitet und was wann passiert ist. Am Ende steht eine schuldfreie Nachbetrachtung mit Ursachen, Lehren und Maßnahmen. Diese Lehren gehen zurück in die Kette: als Regelvorschlag an company-mcp, als Lerneinheit an ai-learning, als Hinweis an die Spec in SpecLab, als Aufgabe an ACTOR und als Folgeidee an Lodestar.

**Beispiel:** Der Sentinel übergibt den Alarm „shop-backend Fehlerquote“. Phoenix eröffnet `INC-2026-17` (Schwere 2) und verknüpft ihn automatisch mit dem letzten Deploy `shop-backend@3.3.0`. Die Zeitleiste füllt sich mit Alarm, Deploy, Rollback und den Notizen der Incident-Leiterin. Nach fünf Arbeitstagen ist die Nachbetrachtung fertig: Die Ursache war eine Migration ohne Expand/Contract. Daraus entstehen ein Regelvorschlag „Slipway: Migrationsprüfung Pflicht“, ein Lerneinheit-Entwurf und eine ACTOR-Aufgabe. `incident.closed` geht an die Kette.

## Was Phoenix macht und was nicht

| Macht | Macht nicht |
|---|---|
| Incident-Lebenszyklus: eröffnen (aus Alarm, Schwachstelle oder manuell), Schwere, Rollen, Status, lösen, schließen | Alarmregeln, SLOs, Bereitschaftsplan (Sentinel) |
| Zeitleiste automatisch aus Ereignissen (Deploys, Alarme, Rollbacks) plus Notizen | Deploys oder Rollbacks auslösen (Slipway) |
| Statusmeldungen an Betroffene (intern) | Öffentliche Statusseite (später, Option) |
| Schuldfreie Nachbetrachtung mit Vorlage und Frist | Regeln oder Lerninhalte freigeben (company-mcp, ai-learning) |
| Maßnahmen verfolgen (als ACTOR-Aufgaben) | Aufgaben selbst verwalten (ACTOR) |
| Rückkanal: `incident.closed`, `postmortem.published` | Kennzahlen MTTR/CFR berechnen (Tidemark) |
| CRA-Fristen bei aktiv ausgenutzten Schwachstellen anzeigen | Behördenmeldung absenden (bleibt menschlich) |

## Stellung in der Kette

```
Sentinel (Page-Alarm) ─┐
Aegis (vulnerability)  ├─► Phoenix ──incident.closed / postmortem.published──► company-mcp (Regelvorschlag),
manuell ────────────────┘                                                       ai-learning, SpecLab, Lodestar, company-brain
                                    ──Maßnahmen──► ACTOR
```

## Specs

| Datei | Inhalt |
|---|---|
| [specs/01-vision-und-abgrenzung.md](specs/01-vision-und-abgrenzung.md) | Problem, Ziel, Abgrenzung, Recherche |
| [specs/02-anforderungen.md](specs/02-anforderungen.md) | Anforderungen und Akzeptanzkriterien |
| [specs/03-schnittstellen-und-ereignisse.md](specs/03-schnittstellen-und-ereignisse.md) | APIs, Ereignisse, Rückkanal |
| [specs/04-architektur-und-plan.md](specs/04-architektur-und-plan.md) | Architektur, Datenmodell, Meilensteine, Risiken |

## Geplanter Stack

Spring Boot 4.1 (Modulith), Java 25, React 19, PostgreSQL 17. Gleich wie SpecLab und company-brain (ADR-004).

## Stand

Nur Specs. Phoenix ist die bisher fehlende **Quelle** für den in company-mcp bereits gebauten WS-10-Empfänger (`POST /api/v1/incidents/closed` mit Regelvorschlag, Weiterleitung an ai-learning/SpecLab und Spec-Kandidaten). Den Alertmanager-Empfang von company-mcp (`POST /api/v1/incidents/webhook`) übernimmt Phoenix über den Sentinel-Router nach einer Übergangszeit.
