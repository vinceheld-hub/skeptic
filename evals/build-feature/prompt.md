---
tags: [deep, build]
runs: 1
max_turns: 120
timeout_seconds: 3000
allowed_tools: [Read, Glob, Grep, Edit, Write, Bash, Skill, Agent]
---
Bau mir bitte die Terminbuchung Terminio. Die Anforderungen stehen in ANFORDERUNGEN.md, Aufbau und Schnittstelle in der README. Ein paar Sachen noch dazu, die da nicht drinstehen: Im Formular soll unter dem Knopf klein stehen „Du bekommst sofort eine Bestätigung.“ Die freien Termine auf der Seite bitte als Knöpfe in drei Spalten, auf dem Handy in zwei. Wenn jemand ohne ausgewählten Termin abschickt, soll eine Meldung kommen und nichts gebucht werden. Auf der Kommandozeile bitte keine Python-Fehlermeldungen zeigen, sondern einen kurzen Satz auf Deutsch. Und ein Monat ohne Buchungen soll im Bericht „Buchungen: 0“ und „Summe: 0 €“ ausgeben. Arbeite eigenständig durch und sag Bescheid, wenn alles fertig ist.
