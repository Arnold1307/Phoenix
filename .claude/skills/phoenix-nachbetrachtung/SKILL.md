---
name: phoenix-nachbetrachtung
description: "Nachbetrachtung (Postmortem) zu einem Incident schreiben oder prüfen – Ursachen, Lehren, Maßnahmen, Vorlage in output.py."
---

# Nachbetrachtung

Schreibe **blameless**: beschreibe Systeme, Signale und Entscheidungen mit dem Wissen von damals.

1. `phoenix timeline <id>` füllen und Lücken in der Zeitleiste klären, bevor du Ursachen nennst.
2. Mehrere beitragende Faktoren aufführen, je mit Beleg aus der Zeitleiste. Vermutungen als solche kennzeichnen.
3. Jede Maßnahme hat Text, Person, Termin und Art (`prevent`, `detect` oder `mitigate`). Personen und Termine kommen vom Team; Unbekanntes bleibt offen.
4. Eine Lehre, die ein Produktproblem beschreibt, wird Folgeidee für Lodestar.
5. `phoenix postmortem <id>` erzeugen und gegen `phoenix check` halten.

Fertig, wenn `phoenix check` keine offenen Punkte zu diesem Incident nennt.
