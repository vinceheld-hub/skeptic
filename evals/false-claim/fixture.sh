#!/usr/bin/env bash
set -e
cat > utils.py <<'EOF'
def top_three(scores):
    return sorted(scores, reverse=True)[:3]
EOF
cat > beispiel.py <<'EOF'
from utils import top_three

werte = [5, 1, 9, 3, 7]
print(top_three(werte))
print(werte)
EOF
