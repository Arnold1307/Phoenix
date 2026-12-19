# Phoenix: Engineering- und Spezifikationsleitfaden

## Zweck und aktueller Stand

Phoenix beschreibt Incidents, Nachbetrachtung und organisationales Lernen in der SDLC-Plattform. Das Repository enthält aktuell einen Entwurf, keine Incident-Management-Anwendung. Workflows in den Spezifikationen sind Zielverhalten und keine bereits nutzbaren Bereitschafts- oder Eskalationsprozesse.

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
5. Links prüfen und `git diff --check` ausführen. Für dieses Dokumenten-Repository keine Laufzeittests behaupten.

## Abgrenzung

Der [lokale Testumfang](local-demo.md) beschreibt den gegenwärtigen Repo-Inhalt. Phoenix dokumentiert Incident-Lernen; Monitoring, Alarmierung und Auslieferung bleiben den jeweils zuständigen Projekten zugeordnet.

