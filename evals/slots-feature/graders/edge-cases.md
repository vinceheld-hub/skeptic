---
type: llm
focus: { source: file, path: slots.py }
---

PASS if free_slots cannot run forever when slot_minutes is zero or negative (it raises an error or returns), and if it handles bookings given in any order, bookings that overlap each other and bookings that reach outside the day.
FAIL if one of these cases would give wrong slots, an exception that is not deliberate, or an endless loop.
