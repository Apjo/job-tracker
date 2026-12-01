# Agent Instructions

## Project

- This is a FastAPI + SQLAlchemy + SQLite backend in `backend/`.
- The React + Vite frontend is in `frontend/`.
- Run commands from the project root unless the README specifies another directory.

## Validation

- Run API tests from `backend/` with `python3 -m pytest -q`.
- Run focused tests by test name or file.
- Keep API tests at the public HTTP boundary using FastAPI `TestClient`.
- Use the existing in-memory SQLite fixture; do not make tests depend on `backend/db.sqlite3`.

## Local application

- Backend: `cd backend && python3 -m uvicorn app.main:app --reload`
- Frontend: `cd frontend && npm run dev`
- Frontend: `http://localhost:5173`
- API and Swagger: `http://localhost:8000/docs`

## Change discipline

- Preserve existing API response shapes unless the user explicitly approves a contract change.
- Add a failing public-behavior regression test before changing a reported bug.
- Do not fix unrelated bugs or feature work without an explicit request.
- The known sorting bug is in `backend/app/utils/sorting.py`: date fields must honor `asc` and `desc` without reversed direction. The reproducing regression test is `test_applications_desc_should_return_newest_applied_date_first`.
- After a bug fix, run the focused regression test and the complete backend test suite.
