# CONTRIBUTORS_ISSUES

Purpose
- Help contributors quickly find well-scoped starter work and maintainers to triage medium-sized contributions.
- Classifies recommended issues into **Good First Issue** (safe, small) and **Help Wanted** (broader / cross-cutting).

How to use this document
- Maintainers: copy the provided issue title + checklist into GitHub issues, add labels and link related PRs.
- Contributors: pick a Good First Issue to get started; Help Wanted items are suitable after familiarizing with the codebase.

Quick repository snapshot
- Tech: Python 3.10+, FastAPI, in-memory task store (no DB).
- Key files: `app/main.py`, `app/db.py`, `app/models.py`, `app/schemas.py`, `app/routes/tasks.py`, `app/routes/export.py`, `app/routes/stats.py`.

---

Good First Issues (recommended for first-time contributors)

1) Fix: normalize `created_at` when importing tasks
- Why: imported tasks may end up with non-datetime `created_at` (int or None). This breaks export, sorting and assumptions in the code.
- Affected files: `app/routes/export.py`, `app/db.py` (InMemoryTaskStore.add / update)
- Acceptance criteria (copyable checklist):
  - [ ] Imported tasks always have `created_at` as a Python `datetime` in the store.
  - [ ] `GET /export/csv` produces ISO 8601 `created_at` values for imported tasks.
  - [ ] Unit tests cover import of tasks with/without `due_date` and assert `created_at` normalization.
- Suggested steps for contributor:
  1. Add normalization logic in `InMemoryTaskStore.add` (and `update` if appropriate) to coerce int/None to `datetime.utcnow()` or `datetime.fromtimestamp()` when integer.
  2. Add unit tests under `tests/test_import_export.py` that call the import endpoint and verify exports and sorting.
  3. Update README or docs with a short note about import behavior.
- Estimate: 1–2 hours
- Labels: Good First Issue, bug, tests
- Suggested issue title: "Fix: normalize created_at when importing tasks"

2) Good: Use UUIDs for task IDs (replace timestamp/hash)
- Why: Current ID generation (timestamp or Python string hash) is non-robust and may collide or be non-deterministic across runs.
- Affected files: `app/routes/tasks.py` (create), `app/routes/export.py` (import)
- Acceptance criteria:
  - [ ] New tasks and imported tasks use `uuid.uuid4().hex` (or equivalent) for `id`.
  - [ ] Tests assert ID format and uniqueness for multiple creations/imports.
- Suggested steps:
  1. Replace timestamp/hash-based ID generation with `uuid.uuid4().hex`.
  2. Add tests that create/import multiple tasks and verify unique IDs.
- Estimate: 30–60 minutes
- Labels: Good First Issue
- Suggested issue title: "Use UUIDs for task IDs (replace timestamp/hash)"

3) Good: Add basic pytest coverage for core endpoints
- Why: There are no tests currently — adding them lowers the bar for future contributors and prevents regressions.
- Affected files: new `tests/` (exercise `app.main:app` via `TestClient`)
- Acceptance criteria:
  - [ ] Tests for create → list → get → delete flow.
  - [ ] Test for `/stats` reflecting created tasks.
  - [ ] Tests runnable locally via `pytest`.
- Suggested steps:
  1. Add `tests/conftest.py` with a TestClient fixture and a fresh `task_store.clear()` between tests.
  2. Add `tests/test_tasks_basic.py` with end-to-end flow tests.
- Estimate: 1–3 hours
- Labels: Good First Issue, tests
- Suggested issue title: "Add basic pytest coverage for core task endpoints"

4) Good: Fix type for list filters to allow the literal "all"
- Why: `StatusLiteral` and `PriorityLiteral` don't include "all" yet routes default to `Query("all")`. This is a type/validation mismatch and confuses IDEs.
- Affected files: `app/schemas.py`, `app/routes/tasks.py`
- Acceptance criteria:
  - [ ] API accepts `?status=all` and `?priority=all` without Pydantic validation errors.
  - [ ] Types updated (e.g., new Literal that includes "all") or route param typed as `str` with explicit validation.
  - [ ] Unit test verifies `?status=all` returns 200 and full list.
- Suggested steps:
  1. Add `StatusFilterLiteral = Literal["all", "pending", "in-progress", "completed"]` (and similar for priority) or change route signature and validate manually.
  2. Add tests for the default and explicit `all` values.
- Estimate: 30–90 minutes
- Labels: Good First Issue, types
- Suggested issue title: "Fix type for list filter to allow 'all' (status/priority)"

5) Good: Add Pydantic validation to disallow past `due_date` (or document current behavior)
- Why: Small UX improvement and straightforward to implement with Pydantic validators.
- Affected files: `app/schemas.py`, `app/routes/tasks.py` (tests)
- Acceptance criteria:
  - [ ] `TaskCreate`/`TaskUpdate` validators reject past dates (or README documents accepting past dates).
  - [ ] Unit tests for rejection and for documented behavior.
- Estimate: 30–60 minutes
- Labels: Good First Issue, validation
- Suggested issue title: "Validate due_date is not in the past"

6) Good: Add OpenAPI examples for Task models and endpoints
- Why: Improves discoverability in `/docs` and helps contributors understand expected payloads.
- Affected files: `app/schemas.py`, route decorators (optional)
- Acceptance criteria:
  - [ ] Pydantic models include `example` fields or route `responses` include `example` data.
  - [ ] `/docs` shows examples for create/import/export operations.
- Estimate: 30–90 minutes
- Labels: Good First Issue, docs
- Suggested issue title: "Add examples to OpenAPI schema for Task endpoints"

7) Good: README — fix project-tree and add Windows setup + example requests
- Why: README currently shows a `backend/` tree and Unix-first activation; small friction for Windows contributors.
- Affected files: `README.md`
- Acceptance criteria:
  - [ ] Correct project tree and Windows-specific setup instructions present.
  - [ ] Add 3 example curl requests (create, list with filters, export csv).
- Estimate: 15–30 minutes
- Labels: Good First Issue, docs
- Suggested issue title: "README: fix project structure and add Windows setup instructions"

8) Good: Small accessibility/nitpick — return JSON error body for 204 delete (consistent responses)
- Why: `DELETE /{id}` returns 204 with no body, but some clients expect JSON errors consistently. Provide a clear 404 JSON response already done; document the 204 behavior in README.
- Affected files: `app/routes/tasks.py`, `README.md`
- Acceptance criteria:
  - [ ] README documents `DELETE` behavior (204 on success, 404 JSON on not-found).
  - [ ] (Optional) Add an integration test asserting 204 has no body.
- Estimate: 15–45 minutes
- Labels: Good First Issue, docs
- Suggested issue title: "Document DELETE behavior and add test for 204 response"

---

Help Wanted (larger / cross-cutting tasks — good for intermediate contributors)

1) Add optional SQLite persistent backend + migrations
- Why: The in-memory store is great for demos but lacks persistence for real usage or integration testing.
- Affected areas: `app/db.py` (introduce an interface), new `app/db/sqlite.py` (implementation), tests, docs, optional Alembic or simple schema init.
- Acceptance criteria:
  - [ ] App can be started in persistent mode (ENV var like `TASKS_DB=sqlite`), creating a local SQLite file.
  - [ ] Migrations or a schema creation script are provided.
  - [ ] Integration tests run against SQLite in CI.
- Suggested approach:
  1. Define a small storage interface (list/get/add/update/delete/clear) and make `InMemoryTaskStore` conform.
  2. Implement a drop-in SQLite backend (using SQLModel/SQLAlchemy or tiny direct SQL) behind the same interface.
  3. Add docs and tests.
- Estimate: 1–3 days
- Labels: Help Wanted, database
- Suggested issue title: "Add optional SQLite persistent backend + migrations"

2) Make `InMemoryTaskStore` concurrency-safe (or document limitation)
- Why: Current store is not thread-safe; under concurrent requests state can be corrupted.
- Affected files: `app/db.py`, tests
- Acceptance criteria:
  - [ ] Add locking (e.g., `threading.RLock`) around mutations OR document single-thread limitation clearly in README.
  - [ ] Add a concurrency test (stress that runs concurrent clients performing mutations) showing no errors.
- Estimate: 4–8 hours
- Labels: Help Wanted, bug
- Suggested issue title: "Make InMemoryTaskStore concurrency-safe (or document limitations)"

3) Add pagination (cursor or offset) to `GET /tasks`
- Why: API should scale to many tasks and this requires API design + tests + docs.
- Affected files: `app/routes/tasks.py`, `app/schemas.py`
- Acceptance criteria:
  - [ ] Add `limit`/`offset` (or cursor) and sensible defaults and maximums.
  - [ ] Update OpenAPI docs and add tests for stable pagination with sorting.
- Estimate: 0.5–2 days
- Labels: Help Wanted, api
- Suggested issue title: "Add pagination to task listing endpoint"

4) CI: add GitHub Actions for tests, linting, and type checks
- Why: Automate validations for PRs and improve contributor confidence.
- Affected files: `.github/workflows/ci.yml`, optional `pyproject.toml` or configs for ruff/mypy/pytest.
- Acceptance criteria:
  - [ ] PRs run pytest and a linter; failures block merging.
  - [ ] Fast, minimal matrix for Python 3.10+.
- Estimate: 2–6 hours
- Labels: Help Wanted, ci
- Suggested issue title: "CI: run tests, lint, and type checks on PRs"

5) Design + implement authentication and per-user task scoping
- Why: Real-world need; introduces user modeling, auth flows and modifies storage semantics.
- Affected areas: `app/models.py`, `app/routes/*`, `app/db.py`, tests, docs
- Acceptance criteria:
  - [ ] ADR (architecture) for chosen auth mechanism (JWT/simple session) and per-user scoping.
  - [ ] PoC protecting endpoints and scoping tasks to the authenticated user.
  - [ ] Tests for auth-required endpoints and unauthorized access.
- Estimate: multiple days
- Labels: Help Wanted, security
- Suggested issue title: "Implement authentication and per-user task scoping"

6) Improve bulk import: per-item validation and partial success reporting
- Why: Currently import will accept items and normalize them silently; better UX is to report item-level errors.
- Affected files: `app/routes/export.py`, `app/schemas.py`
- Acceptance criteria:
  - [ ] Import endpoint returns per-item success/failure details and proper 400 when payload is malformed.
  - [ ] Tests for partial successes and error payload format.
- Estimate: 4–8 hours
- Labels: Help Wanted, api
- Suggested issue title: "Enhance bulk import: per-item validation and error reporting"

7) Add structured logging and basic metrics (observability)
- Why: Helps maintainers diagnose problems and teaches contributors about instrumentation.
- Affected files: add `app/logging.py`, optional `app/middleware.py` for request IDs, add `/metrics` or Prometheus client wiring.
- Acceptance criteria:
  - [ ] Structured logs (JSON) with request ids for each request.
  - [ ] Basic metrics endpoint or Prometheus metrics exported (requests, errors, task_count).
  - [ ] Tests or examples demonstrating metrics increase.
- Estimate: 1–2 days
- Labels: Help Wanted, observability
- Suggested issue title: "Add structured logging and basic metrics"

---

Starter PR (detailed walkthrough) — Fix import-created_at normalization (recommended first PR)
- Why pick this: small, high-impact bugfix that requires touching storage + routes + tests and gives a contributor end-to-end experience.
- Files to change: `app/db.py` (primary), `app/routes/export.py` (review), add tests in `tests/test_import_and_export.py`, update `README.md` (short note)
- Implementation hints:
  1. In `InMemoryTaskStore.add` and `update`, coerce `created_at`:
     - if value is `None` → set to `datetime.utcnow()`
     - if value is an `int` (epoch days or ordinal) → convert using `datetime.fromtimestamp()` or `datetime.utcfromtimestamp()`; if ordinal (from date.toordinal()), use `date.fromordinal()` then set time to 00:00 UTC
     - ensure stored value is always a `datetime` instance
  2. Add tests that call `POST /export/import` with tasks lacking `created_at` or with `due_date` only and assert the CSV and JSON exports contain ISO datetimes.
  3. Add a small property-based test or a pair of parametrized tests to exercise expected inputs.
- Example test assertions to include:
  - `assert isinstance(task.created_at, datetime)` after import
  - `assert re.match(r"\d{4}-\d{2}-\d{2}T", csv_body)` for ISO timestamp
- PR checklist to include in issue body:
  - [ ] Code change + unit tests
  - [ ] README updated (if needed)
  - [ ] All tests pass locally (`pytest`)
  - [ ] Short description + why it matters in PR description

---

Maintainer recommendations (small operations that improve contributor experience)
- Add ISSUE_TEMPLATEs for: Good First Issue, Bug, Feature, Help Wanted (with checklists and required information).
- Add `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, and a short `MAINTAINERS.md` with triage rules.
- Add a small `labels.md` that explains when to use `Good First Issue`, `help wanted`, `design/needs-discussion`, `bug`.
- Add `tests/` and a minimal CI workflow early (failing fast is better than delayed automation).

---

How to pick an issue (for newcomers)
1. Look for `Good First Issue` label.
2. Read the acceptance criteria and run the existing test-suite (or `uvicorn app.main:app`).
3. Ask a quick question on the issue if anything is ambiguous — maintainers should respond with a short pointer to relevant files.

PR guidelines for this project (short)
- Small, single-purpose PRs are preferred (one logical change + tests).
- Include unit tests and update docs if surface behavior changes.
- Reference the issue number and include a checklist of acceptance criteria.

---

If you want, I can:
- generate ready-to-post GitHub issue bodies for N selected items, or
- implement one Good First Issue (code + tests + commit) in the workspace now.  

