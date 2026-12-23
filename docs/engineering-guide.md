# Phoenix: Engineering- und Spezifikationsleitfaden

## Zweck und aktueller Stand

Phoenix ist ein Kommandozeilen-Werkzeug in Python (`src/phoenix/`) mit Tests und Demo. Die Specs beschreiben ein weiter gefasstes Zielbild. Was davon fehlt oder bewusst anders gelöst ist, steht im [README unter Grenzen](../README.md#grenzen).

## Regeln für den Code

- Python 3.12, so wenig Abhängigkeiten wie möglich. Fertige Werkzeuge aufrufen, nicht nachbauen.
- Neues Verhalten zuerst als Test. `pytest` und `python demo/run_demo.py` müssen grün sein.
- Fehlt ein Beleg, ist das Ergebnis „nicht belegt“, nie „in Ordnung“.
- Fremde Eingaben nie durch eine Shell geben, Geheimnisse und Personendaten nie ausgeben.
- Neue oder geänderte Ereignisse brauchen Schema und Fixture in `sdlc-contracts`.

## Verbindliche Dokumente

Die vollständige Spezifikationsbasis liegt unter [`specs/`](../specs/):

1. [Vision und Abgrenzung](../specs/01-vision-und-abgrenzung.md) definiert Zweck und Nicht-Ziele.
2. [Anforderungen](../specs/02-anforderungen.md) beschreibt erwartete Incident- und Lernabläufe.
3. [Schnittstellen und Ereignisse](../specs/03-schnittstellen-und-ereignisse.md) hält Integrationsgrenzen fest.
4. [Architektur und Plan](../specs/04-architektur-und-plan.md) beschreibt den Zielentwurf.

Die [Übersichtsgrafik](overview.svg) hilft bei der Orientierung, ist aber kein Ersatz für die Specs.

## Änderungsablauf

1. Vor Änderungen alle vier Specs lesen und betroffene Anforderungen identifizieren.
2. Den Ablauf von Erkennung/Erfassung über Zuständigkeit und Nachbetrachtung bis zur nachvollziehbaren Maßnahme konsistent beschreiben, soweit es die bestehenden Anforderungen verlangen.
3. Ereignisse, Zuständigkeiten und Datengrenzen an Schnittstellen ebenfalls aktualisieren.
4. Keine realen Incidents, Personen, Bereitschaftszeiten oder ausgeführte Maßnahmen erfinden. Datenschutz- und Sensibilitätsfragen ausdrücklich offenhalten, wenn sie nicht entschieden sind.
5. Links prüfen, `pytest`, `python demo/run_demo.py` und `git diff --check` ausführen.

## Abgrenzung

Die [Demo](local-demo.md) zeigt, was lokal läuft. Phoenix dokumentiert Incident-Lernen; Monitoring, Alarmierung und Auslieferung bleiben den jeweils zuständigen Projekten zugeordnet.

## Git-Historie und Pull Requests

Für freigegebene Historienbereinigungen gilt die lokale
[Checkliste](../.agents/skills/git-historienbereinigung/SKILL.md): Zugangsdaten zuerst
sperren oder rotieren, Referenzen und Sicherungen prüfen und GitHub-PR-Refs gesondert behandeln.
