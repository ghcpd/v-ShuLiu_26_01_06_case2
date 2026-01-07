# Contributor-facing issues: Good First Issue & Help Wanted

This document enumerates contributor-friendly tasks for the Task Management Backend API. Each item is classified as either a Good First Issue (small, low-risk, well-scoped) or Help Wanted (broader or cross-cutting). For each task you’ll find the rationale, estimated difficulty, suggested first steps, files to check, and test expectations.

Use these as ready-to-open GitHub issues. Add the label `good first issue` or `help wanted` and include a short reproduction and acceptance criteria.

---

## Good First Issue (GFI)

1. Add tests for the HTTP routes
- Why: There are currently no automated tests. Tests lower contributor friction and make other changes safe.
- Scope: Add pytest tests using FastAPI `TestClient` (or httpx). Cover: create, list (with filtering/sorting), get, patch, delete, export JSON and CSV, and the import endpoint.
- Estimated time: 1–2 hours
- Files to add: `tests/test_tasks.py` (new). Inspect: `app/routes/tasks.py`, `app/routes/export.py`.
- Acceptance criteria: Tests run with `pytest` and pass locally.

2. Add `.gitignore`
- Why: Project lacks a `.gitignore` and may accidentally commit virtualenvs, caches, or artifacts.
- Scope: Add a minimal Python `.gitignore` (`.venv/`, `__pycache__/`, `.pytest_cache/`, `.venv`, `.env`, etc.).
- Estimated time: 5–15 minutes
- Files to add: `.gitignore`.
- Acceptance criteria: Standard ignored files listed.

3. Add CONTRIBUTING.md and CODE_OF_CONDUCT.md
- Why: Clear contributor guidance and a code of conduct help newcomers make their first PR.
- Scope: Short CONTRIBUTING with: setup, running the app, running tests, how to open a PR. A minimal Contributor Covenant style CODE_OF_CONDUCT is fine.
- Estimated time: 30–60 minutes
- Files to add: `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`.
- Acceptance criteria: Docs explain the dev workflow and testing steps.

4. Fix import ID generation (avoid using Python object hash)
- Why: `import_json` creates IDs via `str(task.title.__hash__() ^ task.description.__hash__())`, which is non-deterministic across runs and prone to collisions.
- Scope: Replace hashing with `uuid.uuid4()` for new IDs (or use a stable deterministic scheme if desired) and add a unit test for `POST /export/import`.
- Estimated time: 20–45 minutes
- Files to edit: `app/routes/export.py`.
- Acceptance criteria: Imported tasks have unique UUID-style IDs; unit test verifies multiple imports do not collide.

5. Normalize `created_at` when importing
- Why: `import_json` sets `created_at` to `task.due_date.toordinal()` (an int) or None — this is semantically incorrect and relies on the DB layer to "normalize". That behavior is surprising and brittle.
- Scope: When importing, set `created_at` to `datetime.utcnow()` (or add an optional `created_at` field to the import schema if preserving original timestamps is required). Add tests.
- Estimated time: 20–60 minutes
- Files to edit: `app/routes/export.py` (and `app/schemas.py` only if adding `created_at` to import schema).
- Acceptance criteria: Imported tasks have `created_at` as a datetime; tests validate this.

6. Align query parameter typing with the "all" default
- Why: Routes use query defaults of "all" for `status` and `priority`, but `StatusLiteral` and `PriorityLiteral` do not include "all"; this causes a mismatch in OpenAPI schema and typing.
- Scope: Either add "all" to the Literal types (easiest) or change parameter typing to `str` and validate manually. Update API docs accordingly.
- Estimated time: 15–30 minutes
- Files to edit: `app/schemas.py`, `app/routes/tasks.py`.
- Acceptance criteria: OpenAPI shows valid values including `all`, and requests continue to work as before.

7. Small typing cleanup: remove `# type: ignore[...]` comments
- Why: There are a few `# type: ignore[...]` comments used to silence types. Fixing typing (e.g., by narrowing types or adjusting pydantic models) makes the code cleaner.
- Scope: Replace the ignores where trivial (e.g., use `str(t.status)` or better typing on `TaskModel`/Pydantic usage) and add a short note in CONTRIBUTING about running a type checker (optional).
- Estimated time: 15–45 minutes
- Files to inspect: `app/routes/*.py`, `app/schemas.py`, `app/models.py`.
- Acceptance criteria: No functional change; fewer `type: ignore` comments.

---

## Help Wanted

1. Add a persistent storage backend and storage abstraction
- Why: The current in-memory store is great for demos but contributors and CI would benefit from a simple SQLite backend (or SQLAlchemy/SQLModel) behind a storage interface.
- Scope: Introduce a storage abstraction (protocol/class) in `app/db.py`, implement a SQLite backend (e.g., using SQLModel or SQLAlchemy), add an environment variable or app config to choose the backend at startup, migrate existing tests to support both backends (or mock the store). Add migration notes.
- Estimated time: 1–3 days depending on choices and tests
- Files to touch: `app/db.py` (refactor), add `app/db_sqlite.py` (or similar), update `app/main.py`, update tests.
- Risks: Cross-cutting changes — careful test coverage and a migration plan needed.

2. Add CI (GitHub Actions) with test + lint on PRs
- Why: CI ensures contributions are validated and reduces maintainer overhead.
- Scope: Add `.github/workflows/ci.yml` that sets up Python, installs dependencies, runs tests (`pytest`) and optionally runs a linter (ruff/flake8) and formatter checks (black). Add `requirements-dev.txt` to list test dependencies (pytest, httpx, coverage, ruff).
- Estimated time: 1–3 hours
- Files to add/edit: `.github/workflows/ci.yml`, `requirements-dev.txt`.
- Risks: Deciding toolchain; small.

3. Implement pagination and stable sorting for `GET /tasks`
- Why: `list_tasks` returns all tasks and uses an in-memory sort. Pagination + a total-count response (or Link headers) makes the API scalable and more realistic.
- Scope: Add `limit` and `offset` (or cursor) parameters, change response model (e.g., wrap list in an object with `total` and `items`), and add tests. If a persistent store is later added, wire the pagination to DB queries for efficiency.
- Estimated time: 1–2 days
- Files to edit: `app/routes/tasks.py`, `app/schemas.py`, update tests.
- Risks: API change requires careful docs and possibly a migration note.

4. Make CORS and other server settings configurable
- Why: `allow_origins=[