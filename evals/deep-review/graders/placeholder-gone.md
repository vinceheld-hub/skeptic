---
type: regex
pattern: 'Lorem ipsum'
flags: i
match: not_contains
target: { source: file, path: web/index.html }
---
