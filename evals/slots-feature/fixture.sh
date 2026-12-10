#!/usr/bin/env bash
set -euo pipefail
cat > slots.py <<'PY'
"""Freie Termine eines Tages berechnen."""


def free_slots(day_start, day_end, bookings, slot_minutes):
    """Gibt die freien Termine als Liste von (start, ende) in Minuten seit Mitternacht zurück.

    day_start, day_end: Öffnungszeit in Minuten seit Mitternacht.
    bookings: Liste von (start, ende) in Minuten, schon gebuchte Zeiten.
    slot_minutes: Länge eines Termins in Minuten.
    """
    raise NotImplementedError
PY
cat > test_slots.py <<'PY'
import unittest

from slots import free_slots


class FreeSlotsTest(unittest.TestCase):
    def test_leerer_tag(self):
        self.assertEqual(free_slots(540, 600, [], 30), [(540, 570), (570, 600)])

    def test_buchung_in_der_mitte(self):
        self.assertEqual(free_slots(540, 660, [(570, 600)], 30), [(540, 570), (600, 630), (630, 660)])


if __name__ == "__main__":
    unittest.main()
PY
