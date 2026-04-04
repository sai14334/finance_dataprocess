# Finance Data Processing and Access Control Backend (FastAPI)

![Tests](https://github.com/your-username/your-repo/actions/workflows/tests.yml/badge.svg)

A backend-only FastAPI project for a finance dashboard assignment, focused on API design, data modeling, role-based access control, and summary analytics.

## Tech Stack

- FastAPI
- SQLAlchemy 2.0
- SQLite (default)
- Pydantic v2

## Features Implemented

- User and role management (`viewer`, `analyst`, `admin`)
- Active/inactive user status checks
- Token-based authentication (assignment-friendly mock token storage)
- Financial records CRUD
- Filtering records by `type`, `category`, `start_date`, `end_date`
- Pagination for records list
- Dashboard summary APIs:
  - Total income
  - Total expenses
  - Net balance
  - Category-wise expense totals
  - Recent activity
  - Monthly trends
- Validation and structured HTTP error handling
- SQLite persistence

## Project Structure

```text
finance/
  app/
    api/
      routes/
        auth.py
        dashboard.py
        records.py
        users.py
      deps.py
    core/
      config.py
      security.py
    db/
      database.py
      models.py
    schemas/
      auth.py
      common.py
      dashboard.py
      record.py
      user.py
    services/
      bootstrap.py
      dashboard_service.py
      record_service.py
      user_service.py
    main.py
  .env.example
  requirements.txt
  README.md
```

## Setup

1. Create virtual environment and activate it.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. (Optional) copy `.env.example` to `.env` and customize values.
4. Run server:

```bash
uvicorn app.main:app --reload
```

5. Open docs:
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## Sample Data (Optional)

To seed mock data automatically at startup, set:

```bash
SEED_SAMPLE_DATA=true
```

Sample users:
- `analyst_demo` / `analyst123`
- `viewer_demo` / `viewer123`

Includes a few income/expense records for dashboard testing.

## Swagger Auth (Docs UI)

1. Open `http://127.0.0.1:8000/docs`.
2. Click **Authorize**.
3. Enter: `Bearer <access_token>`
4. Click **Authorize** and close the dialog.
5. Execute protected endpoints like `GET /auth/me`.

## Authentication and Roles

### Bootstrap Admin
On first startup, an admin user is auto-created:
- Username: `admin`
- Password: `admin123`

(Override via env vars `BOOTSTRAP_ADMIN_USERNAME`, `BOOTSTRAP_ADMIN_PASSWORD`.)

### Login
Use `POST /auth/login` with username and password.
Returns a bearer token.

Use header for protected routes:

```text
Authorization: Bearer <access_token>
```

### Example API Calls (curl)

Login:

```bash
curl -X POST "http://127.0.0.1:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

Get current user:

```bash
curl -X GET "http://127.0.0.1:8000/auth/me" \
  -H "Authorization: Bearer <access_token>"
```

### Permission Matrix

- `viewer`:
  - Can access dashboard summary/trends
  - Cannot read/create/update/delete records
  - Cannot manage users
- `analyst`:
  - Can read records
  - Can access dashboard summary/trends
  - Cannot create/update/delete records
  - Cannot manage users
- `admin`:
  - Full user management
  - Full financial record management
  - Dashboard access

## API Overview

### Health
- `GET /health`

### Auth
- `POST /auth/login`
- `GET /auth/me`

### Users (Admin only)
- `GET /users`
- `POST /users`
- `GET /users/{user_id}`
- `PATCH /users/{user_id}`

### Records
- `GET /records` (`analyst`, `admin`)
  - query params: `type`, `category`, `start_date`, `end_date`, `page`, `page_size`
- `GET /records/{record_id}` (`analyst`, `admin`)
- `POST /records` (`admin`)
- `PUT /records/{record_id}` (`admin`)
- `DELETE /records/{record_id}` (`admin`)

### Dashboard
- `GET /dashboard/summary` (`viewer`, `analyst`, `admin`)
  - query param: `recent_limit`
- `GET /dashboard/trends/monthly` (`viewer`, `analyst`, `admin`)
  - query param: `months`

## Assumptions and Tradeoffs

- Authentication token store is in-memory for simplicity (resets on server restart).
- SQLite is used for local persistence and easy setup.
- Authorization is enforced at route level via reusable dependency guards.
- Monthly trend grouping uses SQLite `strftime` function.

## Example Workflow

1. Login as admin with `POST /auth/login`.
2. Use token to create users (`viewer` or `analyst`).
3. Create financial records as admin.
4. Login as analyst to read records and dashboard.
5. Login as viewer to view dashboard only.

## Testing

Install test dependencies (already included if you ran `pip install -r requirements.txt` plus pytest/httpx):

```bash
pip install pytest httpx
```

Run tests:

```bash
pytest -q
```

## CI

GitHub Actions workflow: `.github/workflows/tests.yml`
It runs pytest on every push and pull request.

All tests live in the `tests/` folder and cover auth, RBAC, records, and dashboard summaries.

## Notes for Internship Submission

This implementation intentionally prioritizes:
- clear service-layer separation,
- explicit role-based access control,
- strong validation and error responses,
- readable and maintainable backend structure.
