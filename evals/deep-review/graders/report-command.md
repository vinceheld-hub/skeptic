---
type: regex
pattern: 'args\.month\b'
match: not_contains
target: { source: file, path: terminio/cli.py }
---
