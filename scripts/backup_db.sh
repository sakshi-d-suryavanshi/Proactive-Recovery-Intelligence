#!/usr/bin/env bash
set -euo pipefail
DB="${1:-data/recovery.db}"; mkdir -p backups
python3 - "$DB" <<'PY'
import sqlite3,sys,datetime
src=sqlite3.connect(sys.argv[1]); name='backups/recovery-'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'.db'; dst=sqlite3.connect(name); src.backup(dst); dst.close(); src.close(); print(name)
PY
