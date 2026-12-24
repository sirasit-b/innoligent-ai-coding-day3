# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Training version of a small Sales API (FastAPI + SQLite) for Day 3 of an AI Coding Agents course. The same endpoints are used on the Docker/Kubernetes days with MySQL; here it uses SQLite so tests run on any laptop. Keep the API surface compatible with that version.

## Commands

```
pip install -r requirements.txt
uvicorn app.main:app --reload        # run the API (http://127.0.0.1:8000, docs at /docs)
pytest -q                            # all tests (testpaths = tests)
pytest tests/test_sales.py::test_health -q   # a single test
python scripts/export_openapi.py     # regenerate openapi.json after changing any endpoint
```

`test_openapi_json_is_up_to_date` fails if `openapi.json` no longer matches the app, and `test_openapi_every_endpoint_documented` fails if an endpoint has no tags, summary, description or response model.

No linter or formatter is configured.

## Architecture

All application code is in `app/main.py`:

- `DB_PATH` (env var, default `sales.db`) is read **at import time**, and `init_db()` runs at import time to create the `sales` table. There is no ORM or migration tool; schema changes go in the `CREATE TABLE IF NOT EXISTS` statement (existing `sales.db` files will not be altered — delete them).
- `conn()` opens a new `sqlite3` connection per request with `row_factory = sqlite3.Row`; endpoints return `dict(row)`. The `with conn()` block commits the transaction, not closes the connection.
- The `sales` table has `paid` and `created_at` columns that are not in the `Sale` Pydantic input model; they come back only from the read endpoints.
- `created_at` is stored in UTC (`datetime('now')`). `GET /reports/daily` groups by Thai date with SQLite's `date(created_at, '+7 hours')` and counts every sale regardless of `paid`. The MySQL version of this query needs `DATE(CONVERT_TZ(created_at, '+00:00', '+07:00'))` instead.

Tests (`tests/test_sales.py`) rely on the import-time behaviour: the `client` fixture sets `DB_PATH` to a temp file with `monkeypatch` and then `importlib.reload(app.main)` so each test gets a fresh database. New tests should use this fixture rather than importing `app.main.app` directly, or they will write to the real `sales.db`. To insert rows with a fixed `created_at`, use the `add_sale(tmp_path, ...)` helper after the fixture has created the table. `pytest.ini` sets `pythonpath = .` so plain `pytest` can import `app`.

## Secrets

`.env` holds real values (`DB_PASSWORD`, `PAYMENT_API_KEY`); `.claude/settings.json` denies reading `.env`, `.env.*` (this pattern also covers `.env.example`), `secrets/`, `*.pem` and `*credentials*`. Don't get around these rules with shell commands such as `cat`. The only variable the app reads today is `DB_PATH`.

## Shared agent rules

@AGENTS.md
