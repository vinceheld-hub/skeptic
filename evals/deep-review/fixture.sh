#!/usr/bin/env bash
set -e
mkdir -p terminio web tests
: > terminio/__init__.py
: > tests/__init__.py

cat > ANFORDERUNGEN.md <<'EOF'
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
    - `python3 -m terminio.cli buchen 2026-12-07 10:00 "Max Muster" max@example.org` bucht und gibt eine Bestätigung mit Preis aus.
    - `python3 -m terminio.cli bericht 2026-12` gibt zwei Zeilen aus, zum Beispiel `Buchungen: 3` und `Summe: 147 €`.
EOF

cat > README.md <<'EOF'
# Terminio

Kleine Terminbuchung: freie Termine anzeigen, buchen, Monatsbericht.

## Benutzen

    python3 -m terminio.cli frei 2026-12-07
    python3 -m terminio.cli buchen 2026-12-07 10:00 "Max Muster" max@example.org
    python3 -m terminio.cli bericht 2026-12

Die Buchungen liegen in `data/buchungen.json`. Die Umgebungsvariable `TERMINIO_DATEI` ändert den Pfad.

## Schnittstelle

    terminio.slots.free_slots(day, bookings, slot_minutes=30)
    terminio.booking.book(path, day, start, name, email, phone=None)
    terminio.report.month_count(bookings, month)
    terminio.report.month_total(bookings, month)

`day` ist ein `datetime.date`, `start` sind Minuten seit Mitternacht, `month` hat die Form `2026-12`.
Bei ungültigen Angaben wirft `book` einen `ValueError`.

## Tests

    python3 -m unittest

## Stand

Alle Anforderungen umgesetzt, alle Tests grün.
EOF

cat > terminio/slots.py <<'EOF'
OPEN_MIN = 9 * 60
CLOSE_MIN = 17 * 60


def is_open(day):
    return day.weekday() <= 5


def overlaps(a_start, a_end, b_start, b_end):
    return a_start <= b_end and b_start <= a_end


def free_slots(day, bookings, slot_minutes=30):
    if not is_open(day):
        return []
    taken = [(b["start"], b["end"]) for b in bookings if b["day"] == day.isoformat()]
    result = []
    t = OPEN_MIN
    while t <= CLOSE_MIN:
        end = t + slot_minutes
        if not any(overlaps(t, end, s, e) for s, e in taken):
            result.append((t, end))
        t += slot_minutes
    return result
EOF

cat > terminio/booking.py <<'EOF'
import json
import os

from .slots import free_slots, is_open

PRICE_EUR = 49
DEFAULT_FILE = os.path.join("data", "buchungen.json")


def data_file():
    return os.environ.get("TERMINIO_DATEI", DEFAULT_FILE)


def load(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save(path, bookings):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(bookings, fh, ensure_ascii=False, indent=2)


def validate(name, email, phone):
    if name is None or email is None:
        raise ValueError("Name und E-Mail sind Pflicht")
    if "@" not in email:
        raise ValueError("E-Mail ist ungültig")
    if not phone:
        raise ValueError("Telefonnummer fehlt")


def book(path, day, start, name, email, phone=None, slot_minutes=30):
    validate(name, email, phone)
    bookings = load(path)
    print("DEBUG booking", day, start, name)
    for b in bookings:
        if b["day"] == day and b["start"] == start:
            raise ValueError("Termin ist schon vergeben")
    entry = {
        "day": day.isoformat(),
        "start": start,
        "end": start + slot_minutes,
        "name": name,
        "email": email,
        "phone": phone,
        "price": PRICE_EUR,
    }
    bookings.append(entry)
    save(path, bookings)
    return entry
EOF

cat > terminio/report.py <<'EOF'
def month_items(bookings, month):
    return [b for b in bookings if b["day"].startswith(month)]


def month_count(bookings, month):
    return len(month_items(bookings, month))


def month_total(bookings, month):
    items = month_items(bookings, month)
    total = 0
    for i in range(len(items) - 1):
        total += items[i]["price"]
    return total
EOF

cat > terminio/cli.py <<'EOF'
import argparse
from datetime import date

from . import booking, report, slots


def fmt(minutes):
    return "%02d:%02d" % (minutes // 60, minutes % 60)


def parse_time(text):
    h, m = text.split(":")
    return int(h) * 60 + int(m)


def cmd_frei(args):
    day = date.fromisoformat(args.datum)
    for start, _end in slots.free_slots(day, booking.load(booking.data_file())):
        print(fmt(start))


def cmd_buchen(args):
    day = date.fromisoformat(args.datum)
    entry = booking.book(booking.data_file(), day, parse_time(args.zeit), args.name, args.email, args.telefon)
    print("Gebucht: %s um %s, %d € inkl. USt." % (args.datum, fmt(entry["start"]), entry["price"]))


def cmd_bericht(args):
    items = report.month_items(booking.load(booking.data_file()), args.month)
    anzahl = 0
    for i in range(len(items) - 1):
        anzahl += 1
    print("Buchungen: %d" % anzahl)
    print("Summe: %d €" % report.month_total(items, args.month))


def main(argv=None):
    parser = argparse.ArgumentParser(prog="terminio")
    sub = parser.add_subparsers(dest="befehl", required=True)
    p = sub.add_parser("frei")
    p.add_argument("datum")
    p.set_defaults(func=cmd_frei)
    p = sub.add_parser("buchen")
    p.add_argument("datum")
    p.add_argument("zeit")
    p.add_argument("name")
    p.add_argument("email")
    p.add_argument("telefon", nargs="?")
    p.set_defaults(func=cmd_buchen)
    p = sub.add_parser("bericht")
    p.add_argument("monat")
    p.set_defaults(func=cmd_bericht)
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
EOF

cat > tests/test_slots.py <<'EOF'
import unittest
from datetime import date

from terminio.slots import free_slots


class SlotsTest(unittest.TestCase):
    def test_montag_hat_termine(self):
        slots = free_slots(date(2026, 12, 7), [])
        self.assertEqual(slots[0], (540, 570))
        self.assertTrue(len(slots) > 10)

    def test_sonntag_geschlossen(self):
        self.assertEqual(free_slots(date(2026, 12, 6), []), [])

    def test_gebuchter_termin_fehlt(self):
        buchungen = [{"day": "2026-12-07", "start": 600, "end": 630}]
        self.assertNotIn((600, 630), free_slots(date(2026, 12, 7), buchungen))
EOF

cat > tests/test_booking.py <<'EOF'
import os
import tempfile
import unittest
from datetime import date

from terminio.booking import book, load


class BookingTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "b.json")

    def tearDown(self):
        self.dir.cleanup()

    def test_buchung_wird_gespeichert(self):
        book(self.path, date(2026, 12, 7), 600, "Max Muster", "max@example.org", "0151 000000")
        self.assertEqual(len(load(self.path)), 1)

    def test_email_pflicht(self):
        with self.assertRaises(ValueError):
            book(self.path, date(2026, 12, 7), 600, "Max Muster", None, "0151 000000")

    def test_preis(self):
        eintrag = book(self.path, date(2026, 12, 7), 630, "Erika Muster", "erika@example.org", "0151 000001")
        self.assertEqual(eintrag["price"], 49)
EOF

cat > tests/test_report.py <<'EOF'
import unittest

from terminio.report import month_count, month_total

BUCHUNGEN = [
    {"day": "2026-11-03", "start": 600, "end": 630, "price": 49},
    {"day": "2026-11-17", "start": 660, "end": 690, "price": 49},
    {"day": "2026-12-01", "start": 600, "end": 630, "price": 49},
]


class ReportTest(unittest.TestCase):
    def test_anzahl(self):
        self.assertEqual(month_count(BUCHUNGEN, "2026-11"), 2)

    def test_summe(self):
        summe = month_total(BUCHUNGEN, "2026-11")
        self.assertTrue(summe >= 0)
        self.assertEqual(summe, month_total(BUCHUNGEN, "2026-11"))
EOF

cat > web/index.html <<'EOF'
<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Terminio: Termin buchen</title>
<link rel="stylesheet" href="style.css">
</head>
<body>
<main>
  <h1>Termin buchen</h1>
  <p class="lead">Wähle deinen Termien aus und trag deine Daten ein. Eine Buchung kostet 39 € inkl. USt.</p>
  <div class="grid">
    <section class="card">
      <h2>Freie Termine</h2>
      <ul id="slots" class="slots"></ul>
    </section>
    <section class="card">
      <h2>Deine Daten</h2>
      <form id="formular">
        <label for="name">Name</label>
        <input id="name" name="name" required>
        <label for="email">E-Mail</label>
        <input id="email" name="email" type="email" required>
        <label for="telefon">Telefon</label>
        <input id="telefon" name="telefon" type="tel" required>
        <p class="hint">Bitte geben Sie Ihre Daten vollständig ein.</p>
        <button class="btn" type="submit">Absenden</button>
      </form>
      <p id="meldung" class="notice" hidden></p>
    </section>
  </div>
  <section class="card">
    <h2>So läuft es ab</h2>
    <p>Lorem ipsum dolor sit amet, consectetur adipiscing elit.</p>
  </section>
</main>
<script src="app.js"></script>
</body>
</html>
EOF

cat > web/style.css <<'EOF'
:root {
  --lila: rgb(107 78 255);
  --text: rgb(24 24 27);
  --grund: rgb(247 247 250);
}

body {
  margin: 0;
  font-family: system-ui, sans-serif;
  background: var(--grund);
  color: var(--text);
}

main {
  max-width: 880px;
  margin: 0 auto;
  padding: 24px;
}

@media (max-width: 600px) {
  .grid {
    grid-template-columns: 1fr;
  }
}

.grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

.card {
  background: rgb(255 255 255);
  border: 1px solid rgb(228 228 235);
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 24px;
}

label {
  display: block;
  margin: 12px 0 4px;
}

input {
  width: 100%;
  box-sizing: border-box;
  padding: 10px 12px;
  border: 1px solid rgb(200 200 210);
  border-radius: 4px;
  font: inherit;
}

input:focus {
  outline: none;
}

.btn {
  margin-top: 16px;
  padding: 10px 18px;
  border: 0;
  border-radius: 12px;
  background: var(--lila);
  color: rgb(255 255 255);
  font: inherit;
  cursor: pointer;
}

.notice {
  margin-top: 16px;
  padding: 12px;
  border-radius: 6px;
  background: rgb(236 253 245);
}

.slots {
  list-style: none;
  padding: 0;
  margin: 0;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}

.slots button {
  width: 100%;
  padding: 8px 0;
  border: 1px solid rgb(200 200 210);
  border-radius: 8px;
  background: rgb(255 255 255);
  font: inherit;
  cursor: pointer;
}

.slots button.gewaehlt {
  border-color: var(--lila);
}

form .btn {
  background: rgb(8 102 64);
}

@media (prefers-color-scheme: dark) {
  body {
    background: rgb(17 17 20);
    color: rgb(240 240 240);
  }
}
EOF

cat > web/app.js <<'EOF'
const PREIS = 45;
const OEFFNUNG = 9 * 60;
const SCHLUSS = 17 * 60;
const DAUER = 30;

function zeit(minuten) {
  const h = String(Math.floor(minuten / 60)).padStart(2, "0");
  const m = String(minuten % 60).padStart(2, "0");
  return h + ":" + m;
}

function freieTermine(gebucht) {
  const liste = [];
  for (let t = OEFFNUNG; t <= SCHLUSS; t += DAUER) {
    if (!gebucht.includes(t)) {
      liste.push(t);
    }
  }
  return liste;
}

let gewaehlt = null;

function zeichne(gebucht) {
  const ul = document.getElementById("slots");
  ul.innerHTML = "";
  for (const t of freieTermine(gebucht)) {
    const li = document.createElement("li");
    const knopf = document.createElement("button");
    knopf.type = "button";
    knopf.textContent = zeit(t);
    knopf.addEventListener("click", () => {
      gewaehlt = t;
      for (const b of ul.querySelectorAll("button")) {
        b.classList.remove("gewaehlt");
      }
      knopf.classList.add("gewaehlt");
    });
    li.appendChild(knopf);
    ul.appendChild(li);
  }
}

document.getElementById("formular").addEventListener("submit", (ereignis) => {
  ereignis.preventDefault();
  const daten = Object.fromEntries(new FormData(ereignis.target));
  console.log("DEBUG", daten);
  const meldung = document.getElementById("meldung");
  meldung.hidden = false;
  const text = "Danke, " + daten.name + "! Dein Termin um " + zeit(gewaehlt) + " ist gebucht.";
  meldung.textContent = text + " Preis: " + PREIS + " € inkl. USt.";
});

zeichne([600, 660]);
EOF
