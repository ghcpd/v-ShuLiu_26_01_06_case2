# Contributors — Good First Issues & Help Wanted

This document identifies candidate contributor tasks for the Task Management Backend (FastAPI) repository and classifies them as **Good First Issue** (small, well-scoped, low-risk) or **Help Wanted** (moderate complexity / cross-cutting). Each item has a short rationale, starter steps, suggested files to touch, and acceptance criteria to help contributors open clear PRs.

---

## How to use this document ✅

- Pick an item that matches your experience and interest.
- For Good First Issues: start a small PR with a focused change + tests and request review.
- For Help Wanted: open an issue describing your proposed approach and ask maintainers for feedback before starting big work.

---

## Good First Issues 🟢 (easy wins — ~30min–3hrs)

1) **Fix import-created_at bug (data type)**
- **Label**: Good First Issue
- **Why**: `POST /export/import` currently sets `created_at` to an integer (via `date.toordinal()`) or `None`. Later code (CSV export) calls `.isoformat()` and can crash.
- **Starter steps**:
  - In `app/routes/export.py` make sure created tasks receive a proper `datetime` for `created_at`. If `created_at` isn't provided, set `datetime.utcnow()`.
  - Add unit tests for importing tasks with/without `due_date` and assert exported CSV/JSON use ISO-formatted `created_at` and no exceptions are thrown.
- **Files**: `app/routes/export.py`, new tests (e.g., `tests/test_import_export.py`)
- **Acceptance**: Importing a task and exporting to CSV/JSON does not raise and `created_at` is a valid ISO timestamp.

2) **Make CSV export robust to missing / non-datetime created_at**
- **Label**: Good First Issue
- **Why**: `export_csv` calls `t.created_at.isoformat()` unguarded.
- **Starter steps**:
  - Safely coerce or format `created_at` (check instance; fallback to empty string or ISO of `datetime.utcfromtimestamp()` if stored as timestamp).
  - Add unit tests to cover tasks with None or non-datetime `created_at`.
- **Files**: `app/routes/export.py`, tests

3) **Use a safer ID generation for imports**
- **Label**: Good First Issue
- **Why**: Current import ID `str(task.title.__hash__() ^ task.description.__hash__())` may collide and is platform-dependent.
- **Starter steps**:
  - Replace with `uuid.uuid4()` for random IDs, or `hashlib.sha1` of `title|description` for deterministic IDs.
  - Add tests validating uniqueness and reproducible format.
- **Files**: `app/routes/export.py`, tests

4) **Add basic unit tests and a test runner (pytest)**
- **Label**: Good First Issue
- **Why**: There are no tests; adding tests lowers barrier for contributors and prevents regressions.
- **Starter steps**:
  - Add `tests/` folder with a few tests using `fastapi.testclient.TestClient`: create/get/update/delete tasks, stats endpoint, import/export basic flows.
  - Add `pytest` to dev dependencies and a simple README testing section.
- **Files**: new `tests/`, update `README.md`, optionally add `requirements-dev.txt`
- **Acceptance**: Tests run locally and in CI (if added) and validate the main API happy paths.

5) **Add GitHub Actions workflow to run tests on PRs**
- **Label**: Good First Issue
- **Why**: CI gives quick feedback to contributors.
- **Starter steps**:
  - Add `.github/workflows/python-app.yml` to run tests for Python 3.10+.
  - Keep workflow minimal (setup, install, run pytest).
- **Files**: new workflow file

6) **Add a CONTRIBUTING.md and issue templates**
- **Label**: Good First Issue
- **Why**: Documenting contribution guidelines and templates reduces friction for new contributors.
- **Starter steps**:
  - Create `CONTRIBUTING.md` with setup, branch, PR, and testing guidance.
  - Add `.github/ISSUE_TEMPLATE/bug.yml` and `feature.yml` with required fields.
- **Files**: `CONTRIBUTING.md`, `.github/ISSUE_TEMPLATE/*`

7) **Pin dependencies in `requirements.txt`**
- **Label**: Good First Issue
- **Why**: Precise pins reduce future CI and local surprises.
- **Starter steps**:
  - Replace `fastapi` and `uvicorn[standard]` with specific versions (e.g., `fastapi==0.95.1`) based on compatibility; optionally include a short comment.
  - Add a note in `README.md` about recommended Python version (3.10+).
- **Files**: `requirements.txt`, `README.md`

8) **Make CORS origins configurable**
- **Label**: Good First Issue
- **Why**: Current `allow_origins=["*"]` is insecure for production and not configurable.
- **Starter steps**:
  - In `app/main.py` read env var `CORS_ORIGINS` (CSV) and pass parsed list to `CORSMiddleware`.
  - Document default and how to set it in README.
- **Files**: `app/main.py`, `README.md`

9) **Add a Dockerfile for development**
- **Label**: Good First Issue
- **Why**: Makes it easier for contributors to run the app in a consistent environment.
- **Starter steps**:
  - Add `Dockerfile` (Python base image, copy repo, install requirements, run uvicorn) and short usage examples in README.
- **Files**: `Dockerfile`, `README.md`

10) **Add OpenAPI examples and improved schema docs**
- **Label**: Good First Issue
- **Why**: Clear examples help contributors and integrate better docs in API docs.
- **Starter steps**:
  - Add `example` values and `description` to Pydantic Fields in `app/schemas.py` for important endpoints.
  - Check `/docs` to ensure examples render.
- **Files**: `app/schemas.py`

---

## Help Wanted 🟡 (moderate complexity / cross-cutting)

1) **Add persistence backend (SQLite) with adapter pattern**
- **Label**: Help Wanted
- **Why**: Current in-memory store loses data on restart; adding persistence requires design changes and migration planning.
- **Design notes**:
  - Define a storage adapter interface (list/get/add/update/delete) and implement an SQLite adapter (SQLAlchemy/SQLModel or lightweight sqlite3 usage).
  - Keep `InMemoryTaskStore` for test/dev convenience; make the store injectable via config or env var.
  - Add migrations (Alembic optional) and a small migration guide.
- **Starter steps**:
  - Propose an adapter API in an issue, choose a library (SQLModel/SQLAlchemy) and outline API compatibility.
  - Implement the adapter and wire up config toggles; add tests for persistence and rollback.
- **Files**: New modules (e.g., `app/storage/sqlite.py`), `app/db.py` refactor, tests, docs
- **Acceptance**: Data persists across restarts; tests verify CRUD via the new adapter.

2) **Improve concurrency safety of `InMemoryTaskStore`**
- **Label**: Help Wanted
- **Why**: The in-memory store isn't thread-safe; when run under multi-threaded servers, it may have race conditions.
- **Starter steps**:
  - Add `threading.Lock()` (or `asyncio` locks if converting to async) to guard writes/updates/deletes.
  - Add stress tests that perform concurrent add/update/delete and verify store consistency.
- **Files**: `app/db.py`, tests

3) **Add pagination and filtering improvements to `GET /tasks`**
- **Label**: Help Wanted
- **Why**: Querying all tasks isn't scalable; pageable endpoints are common in production APIs.
- **Starter steps**:
  - Add `limit` and `offset` or cursor-based paging to `app/routes/tasks.py` and update `InMemoryTaskStore.list_tasks()` to accept optional paging params.
  - Add tests and update docs.
- **Files**: `app/routes/tasks.py`, `app/db.py`, tests, docs

4) **Replace status/priority strings with Python Enums and centralize validation**
- **Label**: Help Wanted
- **Why**: Enums improve type safety across the codebase and reduce magic strings.
- **Starter steps**:
  - Introduce `Enum` types in `app/models.py` or a new `app/enums.py`, update `schemas.py` and endpoints to accept/return these types while preserving backward-compatible JSON.
  - Add migration steps if persistence layer also changes.
- **Files**: `app/models.py`, `app/schemas.py`, `app/routes/*.py`, tests

5) **Add authentication & rate-limiting middleware**
- **Label**: Help Wanted
- **Why**: Production-ready APIs need auth and rate-limiting; implementing this is cross-cutting and requires design decisions.
- **Starter steps**:
  - Add a pluggable auth middleware (API keys or JWT) and a simple in-memory rate limiter with config toggles.
  - Add docs for how to enable auth in development and tests for enforcement.
- **Files**: new `app/middleware` modules, `app/main.py`, docs, tests

6) **Add integration / end-to-end tests and a test fixtures strategy**
- **Label**: Help Wanted
- **Why**: Integration tests will reduce regressions across modules (import/export/stats/tasks flows require coordination).
- **Starter steps**:
  - Add test fixtures (temporary store reset) and integration tests using `TestClient` that cover flows (import → stats → export → delete).
  - Integrate them into CI workflow.
- **Files**: `tests/` (integration), CI workflow

---

## Minor polish & repo hygiene 💡
- Add `pyproject.toml` with `black`/`ruff` or `pre-commit` hooks (Good First Issue).
- Add `mypy` / type-checking job to CI (Help Wanted — decide on strictness).
- Improve README with API examples and how to run a dev server (Good First Issue).

---

## Suggested labels & issue templates
- **Labels**: `good first issue`, `help wanted`, `bug`, `enhancement`, `documentation`, `tests`, `design-decisions`

### Example issue template (short)

**Title**: [Good First Issue] Fix import-created_at bug
**Body**:

- **Summary**: Imported tasks may have non-datetime `created_at` causing CSV export to fail.
- **Steps to reproduce**: POST to `/export/import` with a task that lacks `created_at`, then GET `/export/csv`.
- **Proposed fix**: Ensure imported tasks set `created_at` to `datetime.utcnow()` when missing and add tests.
- **Acceptance criteria**: Import + CSV export does not raise; `created_at` is ISO formatted.

---

## PR checklist (suggestion)
- [ ] I’ve added tests for my change (if applicable)
- [ ] I’ve added or updated documentation (if applicable)
- [ ] Linting passes locally (black/ruff recommended)
- [ ] All CI checks pass

---

## Quick contributor setup notes
- Run locally:
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```
- Tests (after adding pytest):
```bash
pip install -r requirements-dev.txt
pytest -q
```

---

## Next steps we can help with 🔧
- Draft issue markdown for any of the above tasks and open them in the repo.
- Implement a small Good First Issue (fix import-created_at + tests + CI).
- Start a design proposal issue for larger Help Wanted tasks (persistence, auth, pagination).

---

Thanks for making this repository more contributor-friendly — if you want, I can open draft issues or start implementing one of the Good First Issues now.