# Bug report

QA: "Applications list and the Dashboard 'Most recent activity' widget are
showing stale/old entries first, even though the UI is sorted to show the
newest first by default."

Reproduce:
1. Seed the DB (see README).
2. Open /applications — oldest `applied_date` shows at top instead of newest.
3. Open Dashboard — "Most recent activity" shows an application that hasn't
   been touched in months instead of the one updated 2 days ago.

Fix it. Do not change expected API response shapes.
