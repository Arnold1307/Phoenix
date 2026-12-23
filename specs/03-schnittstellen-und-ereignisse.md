# Phoenix 03: Schnittstellen und Ereignisse

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

Status: Entwurf · 12.12.2026

## REST-API (Auszug)

| Methode und Pfad | Zweck | Zugriff |
|---|---|---|
| `POST /api/v1/alerts` | Page-Alarm vom Sentinel-Router (Übergabe, antwortet mit `sdlc-receipt/v1`) | App-Rolle `incident.open` |
| `POST /api/v1/vulnerabilities` | Aktiv ausgenutzte Schwachstelle von Aegis (Übergabe mit Receipt) | `incident.open` |
| `POST /api/v1/incidents` | manuell eröffnen | angemeldet |
| `PATCH /api/v1/incidents/{id}` | Status, Schwere, IC | IC |
| `POST /api/v1/incidents/{id}/notes` | Notiz | Beteiligte |
| `PUT /api/v1/incidents/{id}/postmortem` | Nachbetrachtung bearbeiten | IC, Dienstbesitzer |
| `POST /api/v1/incidents/{id}/postmortem/publish` | veröffentlichen → Maßnahmen an ACTOR, `postmortem.published` | IC |
| `GET /api/v1/incidents?service=&status=&from=` | Liste (Sentinel-Dashboard, Tidemark) | `incident.read` |

**Schweregrad im Vertrag.** Das vorhandene Schema `incident-closed.payload.schema.json` erlaubt `P1`–`P4` (oder `critical`/`high`/`medium`/`low`). Phoenix führt intern S1–S4 und sendet in allen Ereignissen und Übergaben `P1`–`P4` (S1→P1, S2→P2, S3→P3, S4→P4). Feldnamen der Übergabe an `POST /api/v1/incidents/closed` folgen dem Schema: `incident_id`, `severity`, `summary`, `ursache`, `lehren[]`, `betroffener_dienst`, optional `release_id`, `spec_ref`, `ticket_url`, `behebung`.

## Ereignisse

### Produziert

| Typ | Wann | Payload (Entwurf) |
|---|---|---|
| `incident.opened` | Eröffnung | `incident_id`, `severity`, `service`, `environment`, `started_at`, `source` (`alert`/`vulnerability`/`manual`), `suspected_deployment_id` |
| `incident.resolved` | Status `RESOLVED` | `incident_id`, `resolved_at`, `mitigation` (`rollback`/`fix`/`config`/`other`) |
| `incident.closed` | Status `CLOSED`; **entsteht in company-mcp** aus der Übergabe an `POST /api/v1/incidents/closed` (Phoenix sendet das Ereignis nicht selbst, damit es nicht doppelt existiert) | WS-10 A-1 (ID, Schwere, Dienst, Zeitraum, Ursache, Lehren, Commits/Releases, `spec_ref`) + `caused_by_deployment`, `deployment_id`, `spec_refs[]` (bestätigt), `follow_up_ideas[]`, `action_items[] {task_ref, kind}` |
| `postmortem.published` | Veröffentlichung | `incident_id`, `url`, `lessons[]`, `action_items[]`, `contributing_factors[]` |

### Konsumiert (Feed)

`release.deployed`, `release.rolled_back`, `alert.firing`, `alert.resolved`, `slo.budget_exhausted`, `vulnerability.detected`, `task.done` – für Zeitleiste, Deploy-Bezug und Maßnahmenstatus.

## Rückkanal: wer was mit `incident.closed` tut

| Empfänger | Weg (Zustellregel 6.1) | Wirkung | Herkunft |
|---|---|---|---|
| company-mcp | **Übergabe mit Receipt** an vorhandenes `POST /api/v1/incidents/closed` | `incident.closed` im Ereignisspeicher, Regelvorschlag zur Kuratorenfreigabe, Spec-Kandidaten | WS-10 A-2–A-4, **gebaut** |
| ai-learning | Weiterleitung durch company-mcp (vorhanden); künftig zusätzlich `postmortem.published` über Feed für mehr Kontext | unveröffentlichter Lerneinheit-Entwurf | WS-10 A-5 |
| SpecLab | Weiterleitung durch company-mcp bei bestätigter Spec (vorhanden) | Hinweis „Incident nach Release“ an der Spec-Version | WS-10 A-6 |
| Lodestar | Feed | Folgeideen als Meldungen | Lodestar A-9 |
| ACTOR | **Übergabe mit Receipt** (beim Veröffentlichen) | Maßnahmen als Aufgaben | neu |
| company-brain | Feed (`postmortem.published`) | Nachbetrachtung als Wissen | neu |

## Änderungen bei Nachbarn

- **company-mcp:** Alertmanager-Pfad `POST /api/v1/incidents/webhook` nach Übergangszeit abschalten (Alarme kommen über Sentinel-Router und Phoenix); `POST /api/v1/incidents/closed` bleibt und wird additiv um `follow_up_ideas[]`, `caused_by_deployment`, `deployment_id` erweitert; App-Rolle `incident.close` für Phoenix statt geteiltem Token; Ereignis-Feed (WS-24, Voraussetzung).
- **ACTOR:** Aufgabenimport mit `incident_id` (Übergabe mit Receipt, Muster wie Spec-Import).
- **ai-learning, SpecLab, company-brain:** Feed-Konsument je Ereignistyp.
- **sdlc-contracts:** Fixtures/Schemas `incident.opened`, `incident.resolved`, `incident.closed` (vom Entwurf zum Schema), `postmortem.published`.
