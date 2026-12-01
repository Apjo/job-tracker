# Job Application Tracker

Stack: FastAPI + SQLAlchemy + SQLite (backend), React + Vite (frontend).

## Setup

Backend:
```
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python -m app.seed
uvicorn app.main:app --reload
```

Frontend:
```
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173  Backend: http://localhost:8000/docs

## Exercise

1. Read `ISSUE.md`. Fix the bug, with AI assistance, in ~20 min.
2. Run `./reset.sh` to discard all changes and go back to the buggy baseline.
3. Read `FEATURE_SPEC.md`. Implement the feature in ~20 min.
4. `./reset.sh` again any time you want to start over.

See `RESET.md` for what reset does and doesn't touch.
