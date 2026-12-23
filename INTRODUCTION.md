# Einstieg in Phoenix

Ein Incident lässt sich erst schließen, wenn Ursache, Lehre und Maßnahme mit Frist dastehen.

1. Die Demo starten: `python demo/run_demo.py`. Sie zeigt den guten und den schlechten Fall.
2. Das Werkzeug auf ein eigenes Repo loslassen: `phoenix open "Zahlung antwortet nicht" --service shop --severity S2 --ic anna`.
3. Bei Interesse in die CI nehmen, siehe [README](README.md#in-github-actions).

Was Phoenix nicht kann, steht im [README unter Grenzen](README.md#grenzen).

## Aufbau

Code in `src/phoenix/`, Tests in `tests/`:

- `cli.py`: Incidents als Dateien. Exit-Codes: 0 in Ordnung, 1 Befund oder abgelehnt, 2 Fehler.
- `events.py`: Ereignisse im Umschlag sdlc-event/v1. Werkzeuge schreiben JSON-Zeilen; gesendet wird getrennt.
- `incident.py`: Ein Incident ist eine YAML-Datei im Repo. Hier stehen die fachlichen Regeln.
- `intake.py`: Alarme und Ereignisse einlesen: Incidents eröffnen, Zeitleiste füllen, Deploy zuordnen.
- `output.py`: Nachbetrachtung als Markdown und Ereignisse für den Rest der Kette.

Die [Specs](specs/) beschreiben das Zielbild und sind weiter gefasst als der Code. Regeln für Änderungen stehen im
[Engineering-Leitfaden](docs/engineering-guide.md).
