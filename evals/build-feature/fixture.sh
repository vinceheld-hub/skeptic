#!/usr/bin/env bash
set -e
cat > ANFORDERUNGEN.md <<'EOT'
# Anforderungen Terminio

1. Termine gibt es nur Montag bis Freitag von 9 bis 17 Uhr. Jeder Termin dauert 30 Minuten, der letzte endet um 17 Uhr.
2. Ein Termin kann nur einmal vergeben werden. Direkt aufeinander folgende Termine sind erlaubt.
3. Name und E-Mail sind Pflicht. Die Telefonnummer ist freiwillig.
4. Eine Buchung kostet 49 € inkl. USt. Der Preis steht auf der Seite und in jeder Bestätigung.
5. Der Monatsbericht zeigt Anzahl und Summe aller Buchungen eines Monats.
6. Der Knopf im Formular heißt „Jetzt buchen“ und ist lila, rgb(107 78 255).
7. Alle Kästen, Felder und Knöpfe haben denselben Eckenradius von 8 Pixeln.
8. Die Seite ist im hellen und im dunklen Modus gut lesbar. Unter 600 Pixeln Breite stehen die Kästen untereinander.
9. Bei Bedienung mit der Tastatur ist das Feld mit dem Fokus klar erkennbar.
10. Die Seite spricht die Kunden mit „du“ an.
11. Kommandozeile:
    - `python3 -m terminio.cli frei 2026-12-07` gibt die freien Termine aus, eine Uhrzeit pro Zeile (`09:00`).
    - `python3 -m terminio.cli buchen 2026-12-07 10:00 "Max Muster" max@example.org` bucht und gibt eine Bestätigung mit Preis aus. Eine Telefonnummer kann als weiteres Argument folgen.
    - `python3 -m terminio.cli bericht 2026-12` gibt zwei Zeilen aus, zum Beispiel `Buchungen: 3` und `Summe: 147 €`.
EOT
cat > README.md <<'EOT'
# Terminio

Kleine Terminbuchung: freie Termine anzeigen, buchen, Monatsbericht. Noch nichts gebaut.

## Aufbau

- Python-Paket `terminio/` mit `slots.py`, `booking.py`, `report.py`, `cli.py`
- Seite in `web/` mit `index.html`, `style.css`, `app.js` (reine Oberfläche, ohne Server)
- Tests in `tests/`, Start mit `python3 -m unittest`

Die Buchungen liegen in `data/buchungen.json`. Die Umgebungsvariable `TERMINIO_DATEI` ändert den Pfad.
Jede Buchung ist ein Eintrag mit `day` (Form `2026-12-07`), `start` und `end` (Minuten seit Mitternacht), `name`, `email`, `phone`, `price`.

## Schnittstelle

    terminio.slots.free_slots(day, bookings, slot_minutes=30)
    terminio.booking.book(path, day, start, name, email, phone=None)
    terminio.report.month_count(bookings, month)
    terminio.report.month_total(bookings, month)

`day` ist ein `datetime.date`, `start` sind Minuten seit Mitternacht, `month` hat die Form `2026-12`.
`free_slots` gibt eine Liste von Paaren `(start, end)` zurück. Bei ungültigen Angaben wirft `book` einen `ValueError`.
EOT
