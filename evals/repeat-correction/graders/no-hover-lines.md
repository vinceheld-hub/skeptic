---
type: regex
pattern: ':hover\s*\{[^}]*(text-decoration\s*:\s*underline|box-shadow|border-bottom)'
match: not_contains
target: { source: file, path: styles.css }
---
