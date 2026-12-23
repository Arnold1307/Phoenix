# Phoenix 02: Anforderungen und Akzeptanzkriterien

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

Status: Entwurf · 12.12.2026

## Anforderungen

- **A-1 Eröffnen.** Ein Incident entsteht (a) aus einem Page-Alarm des Sentinels (Entwurf, IC = zuständige Bereitschaft), (b) aus `vulnerability.detected` mit `actively_exploited = true` und Umgebung `production` (mindestens S2), (c) manuell. Gleichzeitige Alarme desselben Dienstes innerhalb von 30 Minuten werden demselben offenen Incident zugeordnet statt neue zu eröffnen.
- **A-2 Lebenszyklus.** Status `TRIGGERED → ACKNOWLEDGED → INVESTIGATING → MITIGATED → RESOLVED → CLOSED` (Abbildung auf den Bereich Betrieb der Spec 20-rollen: `INCIDENT → RECOVERED`). `CLOSED` erst mit vollständiger Nachbetrachtung, wenn sie Pflicht ist.
- **A-3 Rollen.** Genau ein IC je Incident (übergebbar, protokolliert); optional Kommunikation. Agenten und Dienstkonten können keine IC-Rolle übernehmen.
- **A-4 Zeitleiste.** Automatische Einträge aus dem Ereignis-Feed für den betroffenen Dienst: `release.deployed`, `release.rolled_back`, `alert.*`, `slo.budget_exhausted`, `vulnerability.detected`; dazu manuelle Notizen und Statuswechsel. Jeder Eintrag mit Zeitpunkt, Quelle, Person/Dienst.
- **A-5 Deploy-Bezug.** Phoenix ordnet den Incident dem letzten `release.deployed` des Dienstes in der Umgebung vor Incident-Beginn zu (`suspected_deployment_id`). Der IC bestätigt oder ändert die Zuordnung (`caused_by_deployment: ja/nein/unklar`). Tidemark nutzt nur bestätigte Zuordnungen für die Änderungsfehlerrate.
- **A-6 Statusmeldungen.** IC oder Kommunikation veröffentlichen Statusmeldungen an einen konfigurierten Kanal (Teams/E-Mail-Verteiler); Pflicht-Takt bei S1 alle 30 Minuten (Erinnerung).
- **A-7 Nachbetrachtung.** Vorlage: Zusammenfassung, Auswirkung (Dauer, betroffene Nutzer, SLO-Verbrauch aus Sentinel), Zeitleiste (vorbefüllt), beitragende Faktoren (systemisch, kein Schuldfeld), was gut lief, Lehren (Liste), Maßnahmen (Liste mit Besitzer, Frist, Art: `prevent`/`detect`/`mitigate`), betroffene Specs (`spec_ref`), Folgeideen. KI-Entwurf aus Zeitleiste über das Gateway erlaubt, als „Entwurf“ markiert. Frist: 5 Arbeitstage nach `RESOLVED` für S1/S2, Erinnerung an Tag 3.
- **A-8 Spec-Zuordnung.** Fehlt `spec_ref`, zeigt Phoenix die Spec-Kandidaten, die company-mcp aus Release → Nachweis ermittelt (`GET /api/v1/incidents?incidentId=…`, vorhandener `SpecCandidateResolver`). Die Bestätigung in der Phoenix-Oberfläche ruft den vorhandenen Endpunkt `POST /api/v1/incidents/{id}/confirm-spec` in company-mcp auf; die Zuordnung liegt damit an einer Stelle (WS-10 A-3). Nichts wird automatisch zugeordnet.
- **A-9 Maßnahmen.** Jede Maßnahme wird beim Veröffentlichen der Nachbetrachtung als ACTOR-Aufgabe übergeben (mit Receipt) und trägt `incident_id`. Phoenix zeigt den Aufgabenstatus aus ACTOR (Feed `task.done`).
- **A-10 Rückkanal.** Beim Schließen übergibt Phoenix den Abschluss an den vorhandenen company-mcp-Empfänger `POST /api/v1/incidents/closed` (Übergabe mit Annahmepflicht, Outbox, Receipt). Format: das bestehende generische Abschlussformat von `IncidentClosedMapper`, additiv erweitert um `follow_up_ideas[]`, `caused_by_deployment`, `deployment_id`. company-mcp erzeugt daraus wie heute `incident.closed`, den Regelvorschlag (WS-10 A-4) und die Weiterleitung an ai-learning (A-5) und SpecLab (A-6). Zusätzlich sendet Phoenix bei veröffentlichter Nachbetrachtung `postmortem.published` (Link, Lehren, Maßnahmen) für Lodestar (Folgeideen über `incident.closed`) und company-brain (Wissen).
- **A-11 CRA-Fristen.** Bei Incidents aus Aegis mit `cra_deadline` zeigt Phoenix die Fristen (Frühwarnung 24 h, Meldung 72 h, Abschlussbericht 14 Tage nach Fix) mit Erinnerung und Feld „gemeldet am / durch“.
- **A-12 Runbook-Prozess.** `docs/incident-prozess.md`: Schweregrade, Rollen, Ablauf, Kommunikationsregeln, Nachbetrachtung (WS-10 A-7, WS-12 A-14). Phoenix verlinkt ihn in jedem Incident.
- **A-13 Idempotenz.** Doppelt zugestellte Alarme und Ereignisse erzeugen keine doppelten Incidents oder Zeitleisteneinträge (Schlüssel: Alertmanager-Fingerprint bzw. `event_id`).

## Akzeptanzkriterien

### AK-1
- **Gegeben** ein Page-Alarm „nicht erreichbar“ für `speclab`
- **Wenn** der Sentinel ihn übergibt
- **Dann** antwortet Phoenix mit Receipt `accepted`, legt einen Incident im Status `TRIGGERED` mit zuständiger Bereitschaft als IC an, und es entsteht `incident.opened`
- **Kritisch** ja

### AK-2
- **Gegeben** drei Alarme desselben Dienstes binnen 10 Minuten
- **Wenn** sie eingehen
- **Dann** gibt es genau einen offenen Incident mit drei Zeitleisteneinträgen

### AK-3
- **Gegeben** ein Incident ohne `spec_ref`, verknüpft mit einem Release mit zwei Specs (WS-10 AK-2)
- **Wenn** die Nachbetrachtung bearbeitet wird
- **Dann** stehen beide Specs als Kandidaten zur Bestätigung, und keine ist automatisch zugeordnet

### AK-4
- **Gegeben** ein S2-Incident ohne vollständige Nachbetrachtung
- **Wenn** der IC ihn schließen will
- **Dann** lehnt Phoenix ab und nennt die fehlenden Pflichtabschnitte
- **Kritisch** ja

### AK-5
- **Gegeben** ein geschlossener Incident mit zwei Lehren, zwei Maßnahmen, `spec_ref` und einer Folgeidee (WS-10 AK-1)
- **Wenn** `incident.closed` verarbeitet ist
- **Dann** gibt es genau einen Regelvorschlag in company-mcp, einen unveröffentlichten Lerneinheit-Entwurf in ai-learning, einen Hinweis an der Spec-Version in SpecLab, zwei ACTOR-Aufgaben mit `incident_id` und eine Meldung in Lodestar

### AK-6
- **Gegeben** dasselbe `incident.closed` wird zweimal zugestellt (WS-10 AK-3)
- **Wenn** die Empfänger es verarbeiten
- **Dann** entsteht jeder Vorschlag nur einmal

### AK-7
- **Gegeben** ein Incident um 14:00 und ein `release.deployed` desselben Dienstes um 13:40
- **Wenn** der Incident eröffnet wird
- **Dann** ist `suspected_deployment_id` dieses Deployment, und die Zuordnung ist bis zur Bestätigung durch den IC als „vermutet“ markiert
