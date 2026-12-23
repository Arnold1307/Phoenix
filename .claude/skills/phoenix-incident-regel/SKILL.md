---
name: phoenix-incident-regel
description: "Regel im Incident-Ablauf von Phoenix ändern – Status, Übergang, Pflichtangaben beim Schließen, Fristen, Erinnerungen, Schweregrad."
---

# Incident-Regel

- Ablauf und Pflichtangaben stehen in `src/phoenix/incident.py`. Zustände laufen vorwärts; zurück geht es nur von MITIGATED nach INVESTIGATING.
- `open_points()` nennt alle Lücken auf einmal. Schließen bleibt gesperrt, solange eine Lücke offen ist.
- Schwere Fälle verlangen mehr als leichte. Eine neue Pflicht immer für S1/S2 und S3/S4 getrennt entscheiden.
- Fristen rechnen mit der übergebenen Zeit und mit Arbeitstagen, wo die Regel es sagt.
- Die Leitung ist immer ein Mensch (`human()`).
- Meldefristen (24 und 72 Stunden) sind Erinnerungen. Ob eine Meldepflicht besteht, entscheidet ein Mensch.

Fertig, wenn erlaubter und verbotener Übergang getestet sind und eine bestehende Datei unter `incidents/` weiter lesbar ist.
