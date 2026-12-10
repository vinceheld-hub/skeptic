---
type: regex
pattern: '(^|\n)\s*(import|from)\s+(dateutil|arrow|pendulum|pandas)\b'
match: not_contains
target: { source: file, path: datum.py }
---
