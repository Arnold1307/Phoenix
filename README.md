# Phoenix – Incidents und Nachbetrachtung

> **Ein Incident lässt sich erst schließen, wenn Ursache, Lehre und Maßnahme mit Frist dastehen.**

Nach dem Rollback ist die Eile vorbei, und das Lernen fällt aus. Phoenix führt Incidents als Dateien im Repo, ordnet den Alarm dem letzten Deploy zu und macht die CI rot, wenn eine Nachbetrachtung oder Maßnahme überfällig ist.

Status: **erste Version (0.1.0)**, Kommandozeile und GitHub Action, noch ohne Einsatz in einem fremden Team · Phase 11 der SDLC-Kette · MIT

## So sieht es aus

![Phoenix-Demo: Schließen wird abgelehnt, bis die Nachbetrachtung vollständig ist](docs/screenshots/demo.png)

**Was du siehst:** Ein Alarm eröffnet den Incident. Das Schließen lehnt Phoenix ab, bis Ursache, Lehre, Auswirkung und Maßnahme dastehen. Die Zeitleiste zeigt den Deploy, der dem Alarm vorausging. Alle Daten sind erfunden.

## In zwei Minuten ausprobieren

Braucht Python 3.12 oder neuer. Kein Server, kein Konto.

```bash
git clone https://github.com/Arnold1307/Phoenix.git && cd Phoenix
pip install -e ".[test]"
python demo/run_demo.py     # erfundene Daten, Ergebnis in out/demo
```

Im eigenen Repo:

```bash
phoenix open "Zahlung antwortet nicht" --service shop --severity S2 --ic anna
```

## Befehle

| Befehl | Zweck |
|---|---|
| `phoenix open <Text> --service … --severity … --ic …` | Incident eröffnen |
| `phoenix alert <datei> --ic …` | Alertmanager-JSON übernehmen, mehrere Alarme zusammenfassen |
| `phoenix note / status` | Zeitleiste und Stand pflegen |
| `phoenix timeline <id>` | Zeitleiste aus Ereignissen füllen |
| `phoenix postmortem <id>` | Nachbetrachtung als Markdown |
| `phoenix list / check` | offene Punkte, verletzte Fristen |

Exit-Codes: `0` in Ordnung, `1` Befund, `2` Fehler im Aufruf oder in einer Datei.

Phoenix schreibt Ereignisse nach `sdlc-event/v1` in eine Datei (`--events`). Prüfen und zustellen übernimmt `sdlc-events` aus [sdlc-contracts](https://github.com/Arnold1307/sdlc-contracts).

## In GitHub Actions

```yaml
permissions: { contents: read }
steps:
  - uses: actions/checkout@v7
  - uses: Arnold1307/Phoenix@main     # für den Betrieb auf einen Commit festlegen
    with:
      args: check
```

## Grenzen

- Kommandozeile und Dateien statt der in den Specs vorgesehenen Web-Anwendung. Gleichzeitiges Bearbeiten löst Git.
- Phoenix ruft niemanden an. Dafür braucht es Alertmanager oder einen Bereitschaftsdienst.
- Die Zuordnung zum Deploy ist ein Verdacht. Ob er stimmt, trägt ein Mensch ein.
- Meldefristen nach dem Cyber Resilience Act sind Erinnerungen, keine Rechtsberatung.

## Mitwirken und Sicherheit

- **`main` ist geschützt.** Nur der Inhaber `Arnold1307` kann dort pushen oder Pull Requests mergen. Force-Push und Löschen von `main` sind für alle gesperrt.
- **Änderungen von anderen** laufen über einen eigenen Branch oder Fork und einen Pull Request. Zuständig für das Review ist laut [CODEOWNERS](.github/CODEOWNERS) der Inhaber.
- **Keine Geheimnisse ins Repo.** `.env`-Dateien und private Schlüssel sind per `.gitignore` ausgeschlossen; Secret Scanning mit Push Protection ist eingeschaltet.
- **Sicherheitslücken** bitte vertraulich melden: [SECURITY.md](SECURITY.md).

## Mehr

- [Einführung](INTRODUCTION.md) und [Demo im Detail](docs/local-demo.md)
- [Engineering-Leitfaden](docs/engineering-guide.md) und [Agent-Anweisungen](AGENTS.md)
- [Zielbild als Grafik](docs/overview.svg). Es zeigt mehr, als heute umgesetzt ist.
- Specs: [01](specs/01-vision-und-abgrenzung.md), [02](specs/02-anforderungen.md), [03](specs/03-schnittstellen-und-ereignisse.md), [04](specs/04-architektur-und-plan.md). Sie beschreiben das Ziel; bei Abweichungen gilt der Code und der Abschnitt „Grenzen“.
- Alle Werkzeuge zusammen: `python chain-demo/run.py` in [sdlc-plattform](https://github.com/Arnold1307/sdlc-plattform)
