# Job Application Tracker

Stack: FastAPI + SQLAlchemy + SQLite (backend), React + Vite (frontend).

## Setup

Run all commands from the project root unless a command says otherwise.

### Backend setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python -m app.seed
```

The seed command creates `db.sqlite3` and adds example companies and applications only if the database has not already been seeded.

Start the backend API:

```bash
cd backend
source venv/bin/activate
python -m uvicorn app.main:app --reload
```

Backend API: <http://localhost:8000>

Swagger UI: <http://localhost:8000/docs>

OpenAPI schema: <http://localhost:8000/openapi.json>

### Frontend setup

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the application in your browser at <http://localhost:5173>.

On macOS, you can also open it directly from the terminal:

```bash
open http://localhost:5173
```

Both the backend and frontend servers must remain running while you use the application.

### Run tests locally

Activate the backend virtual environment, then run pytest from the backend directory:

```bash
cd backend
source venv/bin/activate
python -m pytest -q
```

To run a specific test file:

```bash
python -m pytest tests/test_api.py -q
```

Tests use an isolated in-memory SQLite database and do not modify `backend/db.sqlite3`.

## Exercise

1. Read `ISSUE.md`. Fix the bug, with AI assistance, in ~20 min.
2. Run `./reset.sh` to discard all changes and go back to the buggy baseline.
3. Read `FEATURE_SPEC.md`. Implement the feature in ~20 min.
4. `./reset.sh` again any time you want to start over.

See `RESET.md` for what reset does and doesn't touch.

## API Reference

Base URL: `http://localhost:8000`

Interactive docs: `http://localhost:8000/docs`

OpenAPI schema: `http://localhost:8000/openapi.json`

No authentication is implemented. All requests and responses use JSON unless noted.

### Shared schemas

```json
// Company
{
  "id": 1,
  "name": "Example Inc",
  "website": "https://example.com"
}
```

- `id`: integer
- `name`: required string; unique
- `website`: optional string or `null`

```json
// Application
{
  "id": 1,
  "role": "Backend Engineer",
  "status": "APPLIED",
  "applied_date": "2026-12-01",
  "notes": "Prepare for interview",
  "company_id": 1,
  "last_update_date": "2026-12-01",
  "company": {
    "id": 1,
    "name": "Example Inc",
    "website": "https://example.com"
  }
}
```

- `role`: required string
- `status`: `APPLIED`, `PHONE_SCREEN`, `ONSITE`, `OFFER`, `REJECTED`, or `GHOSTED`
- `applied_date`: ISO date (`YYYY-MM-DD`)
- `notes`: optional string or `null`
- `company_id`: required integer identifying an existing company
- `last_update_date`: ISO date, updated when an application is patched
- `company`: nested company object

`422 Unprocessable Entity` is returned for invalid or missing request fields. Explicit missing application responses use `404 {"detail":"Application not found"}`.

### `GET /`

Health/root check.

Request: no parameters.

Response: `200 OK`

```json
{
  "status": "ok"
}
```

### `GET /companies/`

List all companies ordered by name ascending.

Request: no parameters.

Response: `200 OK`

```json
[
  {
    "id": 1,
    "name": "Example Inc",
    "website": "https://example.com"
  }
]
```

### `POST /companies/`

Create a company.

Request body:

```json
{
  "name": "Example Inc",
  "website": "https://example.com"
}
```

- `name`: required string
- `website`: optional string or `null`

Response: `200 OK`, with the created company:

```json
{
  "id": 1,
  "name": "Example Inc",
  "website": "https://example.com"
}
```

A duplicate company name can cause an unhandled database integrity error and `500 Internal Server Error`.

### `GET /applications/`

List applications, optionally filtered and sorted.

Query parameters:

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `status` | string or omitted | omitted | Filter by an application status listed above |
| `sort_by` | string | `applied_date` | SQLAlchemy model field used for ordering |
| `direction` | `asc` or `desc` | `desc` | Requested ordering direction |

Example: `/applications/?status=APPLIED&sort_by=applied_date&direction=desc`

Response: `200 OK`, with an array of application objects:

```json
[
  {
    "id": 1,
    "role": "Backend Engineer",
    "status": "APPLIED",
    "applied_date": "2026-12-01",
    "notes": "Prepare for interview",
    "company_id": 1,
    "last_update_date": "2026-12-01",
    "company": {
      "id": 1,
      "name": "Example Inc",
      "website": "https://example.com"
    }
  }
]
```

An unknown `sort_by` can cause `500 Internal Server Error`. Date fields are treated through a shared direction helper that reverses `asc` and `desc`; for example, `sort_by=applied_date&direction=desc` is effectively ascending.

### `POST /applications/`

Create an application.

Request body:

```json
{
  "role": "Backend Engineer",
  "status": "APPLIED",
  "applied_date": "2026-12-01",
  "notes": "Prepare for interview",
  "company_id": 1
}
```

- `role`: required string
- `status`: optional; defaults to `APPLIED`
- `applied_date`: required ISO date
- `notes`: optional string or `null`
- `company_id`: required integer

Response: `200 OK`, with the created application object.

A nonexistent `company_id` is not explicitly validated and may cause a database error and `500 Internal Server Error`.

### `GET /applications/{application_id}`

Get one application.

Path parameter: `application_id` integer.

Response: `200 OK`, with an application object.

Not found:

```json
{"detail": "Application not found"}
```

Status: `404 Not Found`.

### `PATCH /applications/{application_id}`

Update an existing application. Fields omitted from the request remain unchanged.

Path parameter: `application_id` integer.

Request body: all fields are optional.

```json
{
  "role": "Senior Backend Engineer",
  "status": "PHONE_SCREEN",
  "notes": "Updated notes"
}
```

- `role`: optional string
- `status`: optional application status
- `notes`: optional string or `null`

On a successful update, `last_update_date` is set to the current date.

Response: `200 OK`, with the updated application object.

Not found: `404 {"detail":"Application not found"}`.

### `DELETE /applications/{application_id}`

Delete an application.

Path parameter: `application_id` integer.

Response: `200 OK`

```json
{
  "ok": true
}
```

Not found: `404 {"detail":"Application not found"}`.

### `GET /stats/`

Get aggregate application statistics.

Request: no parameters.

Response: `200 OK`

```json
{
  "total": 6,
  "by_status": {
    "APPLIED": 3,
    "PHONE_SCREEN": 1,
    "ONSITE": 1,
    "OFFER": 1
  },
  "most_recent_activity": {
    "id": 6,
    "role": "Frontend Engineer",
    "status": "OFFER",
    "applied_date": "2026-11-20",
    "notes": null,
    "company_id": 2,
    "last_update_date": "2026-12-01",
    "company": {
      "id": 2,
      "name": "Another Company",
      "website": null
    }
  }
}
```

- `total`: total application count
- `by_status`: status names mapped to counts
- `most_recent_activity`: application object or `null`

When there are no applications:

```json
{
  "total": 0,
  "by_status": {},
  "most_recent_activity": null
}
```

Implementation detail: the recent-activity query requests `last_update_date` with `direction=desc`, but the shared date sorter reverses date directions, so the returned record is the earliest `last_update_date` rather than the latest.
