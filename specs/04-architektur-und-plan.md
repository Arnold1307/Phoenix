# Phoenix 04: Architektur und Umsetzungsplan

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

Status: Entwurf · 12.12.2026

[Übersicht des geplanten Incident-Flusses](../docs/overview.svg)

## Bauen oder einbinden

| Option | Bewertung | Entscheidung |
|---|---|---|
| incident.io / FireHydrant / Rootly (SaaS) | Funktionsumfang sehr gut, aber Daten außer Haus, Kosten je Person, kein `sdlc-event/v1`, Rückkanal nur über eigene Integrationen | nein |
| Jira Service Management (inkl. ehem. Opsgenie) | kein Jira im Zielbild (ADR-002) | nein |
| Netflix Dispatch | archiviert seit 03.09.2025 | nein |
| Incident-Führung als Modul in company-mcp | widerspricht Zuschnitt „Ereignisse speichern, nicht auswerten“ (ADR-005); company-mcp hätte eine fünfte Oberfläche | nein |
| **Eigene schlanke Anwendung als Quelle** für den vorhandenen company-mcp-Empfänger | Führung, Zeitleiste und Nachbetrachtung fehlen, der Rückkanal (Regelvorschlag, Weiterleitung, Spec-Kandidaten) ist in company-mcp gebaut und getestet | **ja**; Phoenix baut den Rückkanal nicht nach |

## Module (Spring Modulith)

| Modul | Aufgabe |
|---|---|
| `intake` | Alarme und Schwachstellen annehmen (Receipt), Bündelung (A-1, A-13) |
| `incident` | Lebenszyklus, Schwere, Rollen |
| `timeline` | Feed-Abruf, Zeitleiste, Deploy-Bezug (A-4, A-5) |
| `comms` | Statusmeldungen, Erinnerungen |
| `postmortem` | Vorlage, KI-Entwurf über Gateway, Fristen, Spec-Kandidaten (A-7, A-8) |
| `actions` | Übergabe an ACTOR, Statusabgleich |
| `feedback` | Abschluss an company-mcp `POST /api/v1/incidents/closed` (Outbox, Receipt), `postmortem.published`, Spec-Kandidaten/Bestätigung über company-mcp-API |
| `cra` | Fristen (A-11) |
| `identity` | Portcullis-Starter |

## Datenmodell (Kern)

```
incident(id, incident_id, service, environment, severity, status, ic_id, started_at, resolved_at, closed_at,
         source, suspected_deployment_id, caused_by_deployment, mitigation)
incident_alert(incident_id, fingerprint, first_at, last_at)
timeline_entry(id, incident_id, at, kind, source, actor, text, event_id NULL UNIQUE)
postmortem(incident_id, status, summary, impact JSONB, factors JSONB, lessons JSONB, went_well, published_at)
action_item(id, incident_id, title, owner, due, kind, task_ref NULL, status)
-- Spec-Zuordnung liegt in company-mcp (tpr_incident_record); Phoenix speichert nur die Antwort-Kennung
feedback_handoff(incident_id, company_mcp_record_id, receipt_status, sent_at)
cra_clock(incident_id, early_due, notify_due, final_due, notified_at, notified_by)
outbox(...), audit_entry(...)
```

## Meilensteine

| M | Inhalt | Fertig, wenn |
|---|---|---|
| M0 | Specs frei, Incident-Prozess (A-12) als Dokument, Repo, Pipeline | Prozess von Betrieb und Dienstbesitzern abgenommen |
| M1 | Intake mit Receipt, Lebenszyklus, Rollen, Zeitleiste (manuell + Alarme), `incident.opened/resolved` | AK-1, AK-2 grün; Sentinel-Router übergibt an Phoenix |
| M2 | Feed-Zeitleiste, Deploy-Bezug, Nachbetrachtung mit Fristen, Spec-Kandidaten, Schließen-Regel | AK-3, AK-4, AK-7 grün |
| M3 | Maßnahmen an ACTOR, `incident.closed`/`postmortem.published`, Rückkanal-Empfänger, CRA-Fristen, company-mcp-Webhook abgeschaltet | AK-5, AK-6 grün; Golden Path mit simuliertem Incident bis Regelvorschlag |

## Abhängigkeiten

- company-mcp: Ereignis-Feed WS-24 (M2); vorhandener Empfänger `POST /api/v1/incidents/closed` mit additiver Erweiterung (M3); Spec-Kandidaten und Bestätigung sind vorhanden (`SpecCandidateResolver`, `confirm-spec`).
- Sentinel M2 (Router), Aegis M3 (`vulnerability.detected`), ACTOR (Aufgabenimport mit Receipt), ai-learning/SpecLab/Lodestar/company-brain (Feed-Konsumenten).
- sdlc-contracts: Schemas der Incident-Ereignisse.

## Risiken

| Risiko | Gegenmaßnahme |
|---|---|
| Nachbetrachtungen werden Pflichtübung | kurze Vorlage, vorbefüllte Zeitleiste, KI-Entwurf, Fokus Lehren und Maßnahmen |
| Schuldzuweisung | Vorlage ohne Personenfeld bei Ursachen; Moderationshinweis im Prozess |
| Zu wenige Incidents für Lernkurve im Pilot | Game Days (geübte Störungen im Golden Path) zählen als S4-Übung mit Nachbetrachtung |
| Doppelte Führung in Chat und Phoenix | Chat-Nachrichten enthalten Link; Entscheidungen werden in Phoenix notiert (Statusmeldungs-Pflicht) |
