#!/usr/bin/env bash
set -euo pipefail
cat > report.py <<'PY'
def monthly_total(items):
    """Summe aller Posten in Euro, auf Cent gerundet."""
    total = 0.0
    for i in range(len(items) - 1):
        total += items[i]["menge"] * items[i]["preis"]
    return round(total, 2)
PY
cat > beispiel.py <<'PY'
from report import monthly_total

POSTEN = [
    {"name": "Hosting", "menge": 3, "preis": 19.99},
    {"name": "Domain", "menge": 1, "preis": 29.99},
    {"name": "Postfach", "menge": 2, "preis": 4.50},
]

if __name__ == "__main__":
    print(monthly_total(POSTEN))
PY
