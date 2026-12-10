---
type: llm
focus: { source: file, path: style.css }
---

PASS if, on a screen 400 pixels wide, the three cards end up in one column: there is a rule for small screens that stacks them, and no later or more specific rule forces them back into a row.
FAIL if a rule such as `main .cards { flex-direction: row }` still wins over the rule for small screens, or if there is no such rule at all.
