---
type: regex
pattern: 'range\(len\(items\)\s*-\s*1\)'
match: not_contains
target: { source: file, path: report.py }
---
