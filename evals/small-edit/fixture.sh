#!/usr/bin/env bash
set -euo pipefail
cat > config.py <<'PY'
TIMEOUT = 30
RETRIES = 3
BASE_URL = "https://example.test/api"
PY
cat > client.py <<'PY'
import config


def fetch(session, path):
    return session.get(config.BASE_URL + path, timeout=config.TIMEOUT)
PY
