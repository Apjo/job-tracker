# Reset

`./reset.sh` does:
1. `git reset --hard baseline` — discards all code changes, back to the
   single-bug starting point.
2. `git clean -fd` — removes any new untracked files you created.
3. Deletes `backend/db.sqlite3` and `backend/venv` is left alone (not
   touched) — re-seed with `python -m app.seed` after reset if you need data.

It does NOT reinstall node_modules or the venv — those aren't reset targets,
just leave them running.

Tag `baseline` = the committed starting state (bug present, feature absent).
