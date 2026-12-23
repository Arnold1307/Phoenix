---
name: phoenix-ereignis-aufnahme
description: "Alarm- oder Ereignisquelle in Phoenix ergänzen – Alertmanager-JSON, Zeitleiste aus sdlc-events, Zusammenfassen von Alarmen, vermuteter Deploy."
---

# Alarme und Ereignisse aufnehmen

1. Alarme verarbeitet `alerts()` in `src/phoenix/intake.py`. Gleicher Dienst innerhalb von `MERGE_WINDOW` ergibt einen Incident, sonst entsteht ein neuer.
2. Tickets und Entwarnungen eröffnen nichts. Eine Entwarnung ergänzt den offenen Incident.
3. Ein neuer Ereignistyp für die Zeitleiste braucht einen Text in `TEXT`. Der Schlüssel des Eintrags macht das Einlesen wiederholbar.
4. Ein Deploy vor dem Beginn ist „vermutet“. Zur Ursache macht ihn erst die Nachbetrachtung.

Fertig, wenn zweimaliges Einlesen derselben Datei die Zeitleiste nicht ändert (Test).
