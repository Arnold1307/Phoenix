# Einführung in Phoenix

Phoenix soll die Führung eines Incidents mit systematischem Lernen verbinden. Die Anwendung ist als Quelle für den bereits vorhandenen Abschluss-Empfänger in company-mcp geplant; sie baut dessen Rückkanal nicht nach.

![Geplanter Phoenix-Ablauf](docs/overview.svg)

## Erste Schritte

1. Lies die [Vision](specs/01-vision-und-abgrenzung.md) zu Rollen, Schweregraden und Grenzen zu Sentinel und Slipway.
2. Die [Anforderungen](specs/02-anforderungen.md) erklären Lebenszyklus, Deploy-Bezug, Nachbetrachtung und Maßnahmen.
3. Der [Schnittstellenentwurf](specs/03-schnittstellen-und-ereignisse.md) trennt Übergaben und Ereignisse; der [Umsetzungsplan](specs/04-architektur-und-plan.md) beschreibt Module und Abhängigkeiten.

Hier liegen derzeit nur Specs. Es gibt noch keine Anwendung, Installation oder ausführbaren Projektbefehle in diesem Repository.

## Lokale Testdaten

Es gibt keine ausführbare Anwendung, Testkonten oder erzeugte Incident-
Testdaten. Geplante Beispiele sind in [docs/local-demo.md](docs/local-demo.md)
von implementierten Tests abgegrenzt.

## Engineering-Leitfaden und Agenten

- [Engineering- und Spezifikationsleitfaden](docs/engineering-guide.md)
- [Agent-Anweisungen](AGENTS.md)
- [Skills](.agents/skills/) und [Agents](.agents/agents/)
