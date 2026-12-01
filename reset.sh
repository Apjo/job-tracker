#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
git reset --hard baseline
git clean -fd
rm -f backend/db.sqlite3
echo "Reset to baseline. Re-seed with: cd backend && python -m app.seed"
