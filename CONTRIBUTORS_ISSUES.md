# CONTRIBUTORS_ISSUES

This document enumerates contribution-friendly tasks for the Task Management Backend API. Each item is classified as either **Good First Issue** (small, well-scoped, low-risk) or **Help Wanted** (moderate to cross-cutting effort that may require broader architectural/context understanding). Each issue contains: motivation, repro (if applicable), suggested change, test guidance, and labels/priority suggestions to help maintainers triage and contributors get started quickly.

---

## How to use this document ✅

- Maintainers can copy any section into an issue body when opening GitHub issues.
- Contributors: pick a Good First Issue to get started. Each entry includes suggested tests and acceptance criteria.
- If you'd like the maintainers to open an issue or draft a PR for you, mention it in the issue and link to the section.

---

## Good First Issues (Beginner-friendly) 🟢

1) Normalize `created_at` values in the storage layer
- **Files:** `app/db.py`, optionally tests under `tests/`
- **Type:** Bug fix / small refactor
- **Why:** `routes/export.import_json` may create TaskModel instances where `created_at` is not a `datetime` (e.g., using `toordinal()`), and `export_csv` calls `created_at.isoformat()` which will break on non-datetime values.
- **Repro steps:**
  1. POST `/export/import` with a payload whose `due_date` is set (this code path currently sets `created_at` to a non-datetime value), or construct a TaskModel with a non-datetime `created_at` and add to store.
  2. GET `/export/csv` and observe an exception when trying to call `.isoformat()`.
- **Suggested change:** In `InMemoryTaskStore.add`, ensure `task.created_at` is a `datetime`. Convert known numeric forms (e.g., integer timestamps) to `datetime`, or set to `datetime.utcnow()` if invalid.
- **Tests:** Add unit test showing importing tasks with `due_date` or non-datetime `created_at` does not break `export_csv`, and that exported CSV contains ISO datetimes.
- **Labels:** `good first issue`, `bug`, `tests`, `low pri`
- **Difficulty:** Easy — Good First Issue

---

2) Use stable UUIDs for imported task IDs
- **Files:** `app/routes/export.py`
- **Type:** Small improvement / reliability
- **Why:** Current ID generation uses `str(task.title.__hash__() ^ task.description.__hash__())` which is unstable across Python runs and can collide.
- **Suggested change:** Use `uuid.uuid4()` (e.g., `str(uuid.uuid4())`) when creating new task IDs during import.
- **Tests:** Add a test that imports multiple tasks and asserts unique, valid UUID-formatted IDs.
- **Labels:** `good first issue`, `enhancement`
- **Difficulty:** Easy — Good First Issue

---

3) Fix query param typing for `status` and `priority` default "all"
- **Files:** `app/routes/tasks.py`, `app/schemas.py`
- **Type:** Minor typing/validation fix
- **Why:** Query parameters default to the string "all" for filtering, but the `StatusLiteral`/`PriorityLiteral` do not include that value so the code uses `# type: ignore` and the types are inconsistent.
- **Suggested change:** Update typing to allow the literal "all":
  - Introduce `AllStatus = Literal['all'] | StatusLiteral` (or `Union`) for the query parameter type; or change default to `None` and treat `None`/`all` equivalently in code.
- **Tests:** Add a type-check step in CI or a test that asserts `GET /tasks?status=all` returns results without runtime error.
- **Labels:** `good first issue`, `type:cleanup`
- **Difficulty:** Easy — Good First Issue

---

4) Add CONTRIBUTING.md and expand README with contribution & testing instructions
- **Files:** `CONTRIBUTING.md`, `README.md`
- **Type:** Documentation / onboarding
- **Why:** Current README is minimal; there is no `CONTRIBUTING.md` or PR guidance for first-time contributors.
- **Suggested change:** Add a `CONTRIBUTING.md` with local setup, how to run tests, style guidelines, and a small PR checklist; add short section in README linking to it.
- **Tests:** N/A; ensure documentation builds (if applicable) and instructions are clear for Windows and Unix users.
- **Labels:** `good first issue`, `documentation`
- **Difficulty:** Very easy — Good First Issue

---

5) Add minimal tests for CRUD endpoints
- **Files:** new `tests/test_tasks.py`
- **Type:** Testing / CI prep
- **Why:** No tests currently exist. Adding tests for the basic happy paths helps contributors iterate safely.
- **Suggested change:** Add `pytest` tests using `fastapi.testclient` to cover: create, read, update (patch), delete, list with filters, import and CSV export happy path.
- **Tests:** The tests themselves are the deliverable; include fixtures that start with a clean `task_store.clear()`.
- **Labels:** `good first issue`, `tests`
- **Difficulty:** Easy — Good First Issue

---

6) Make `in-progress` stats field consistent and clearer
- **Files:** `app/schemas.py`, `app/routes/stats.py`
- **Type:** Small API clarity
- **Why:** `TaskStats` uses `in-progress` as an alias while local variable uses `in_progress`. Align names and document alias behavior for OpenAPI clarity.
- **Suggested change:** Keep `in_progress` as the attribute name and use `alias="in-progress"` only for external representation, ensuring `allow_population_by_field_name=True` is set (already present). Update docs to mention the exported field name.
- **Tests:** Add a test that GET `/stats` returns the expected key (check both alias and internal name via Pydantic parsing).
- **Labels:** `good first issue`, `docs`
- **Difficulty:** Very easy — Good First Issue

---

## Help Wanted (Moderate / Cross-cutting) 🟡

1) Add CI (GitHub Actions) with tests and linters
- **Files:** `.github/workflows/ci.yml` (new)
- **Type:** Automation / infra
- **Why:** Automated testing & linting on PRs will make merging safer and onboarding easier.
- **Suggested change:** Add a workflow to run `pytest`, a linter (e.g., `ruff` or `flake8`), type-checks with `mypy` (or `pyright`), and optionally run `black --check`.
- **Tests:** The workflow should fail on regressions; update README with status badge once available.
- **Labels:** `help wanted`, `ci`
- **Difficulty:** Medium — Help Wanted

---

2) Add comprehensive tests & increase coverage (edge cases)
- **Files:** `tests/` (many files)
- **Type:** Testing
- **Why:** Beyond basic happy paths, tests should cover validation errors, malformed import payloads, race conditions, and edge cases in sorting/filtering/pagination.
- **Suggested change:** Add fixtures and parametrized tests for validation, bad input, and concurrent access patterns to reveal data races in a multi-threaded server.
- **Labels:** `help wanted`, `tests`, `medium pri`
- **Difficulty:** Medium — Help Wanted

---

3) Add pagination to `GET /tasks`
- **Files:** `app/routes/tasks.py`, `app/schemas.py`
- **Type:** API feature & design
- **Why:** Listing all tasks becomes problematic with large datasets. Pagination is a common enhancement but requires API decision (offset vs cursor) and documentation.
- **Suggested change:** Implement simple offset/limit first (add `limit` and `offset` query parameters), document behavior, and add tests. Consider a cursor-based approach as follow-up.
- **Labels:** `help wanted`, `api`, `enhancement`
- **Difficulty:** Medium — Help Wanted

---

4) Improve import validation & idempotency/deduplication policy
- **Files:** `app/routes/export.py`, new `app/utils.py` if needed
- **Type:** Behavior & UX
- **Why:** Currently import accepts arbitrary `TaskCreate` objects and creates new tasks for each. Projects may want deduplication or merge strategies.
- **Suggested change:** Add a validation step to detect duplicates by title and description (or expose an option to dedupe), and define an idempotency policy (e.g., `If-None-Match` or explicit id fields in import schema).
- **Tests:** Parametrized tests for repeated imports and optional dedupe behaviors.
- **Labels:** `help wanted`, `api`, `design`
- **Difficulty:** Medium — Help Wanted

---

5) Add an optional persistent backend (SQLite) and abstract storage
- **Files:** new `app/storage.py` or `app/db_sqlite.py`, modifications to DI in `main.py`
- **Type:** Architecture / medium-large
- **Why:** The in-memory store is fine for demos, but a persistent option helps integration testing and real-world usage.
- **Suggested change:** Introduce a storage interface/abstract class; provide an SQLite implementation using `sqlite3` or an ORM (SQLAlchemy or SQLModel). Make switching the implementation a configuration option.
- **Tests:** Integration tests with SQLite, migration notes, and sample config in README.
- **Labels:** `help wanted`, `backend`, `architecture`
- **Difficulty:** Larger — Help Wanted

---

## Suggested issue templates (copyable) 🧩

### Good First Issue template
```
Title: [Good First Issue] Short description

**Describe the bug or improvement**
A short summary of the issue and why it's helpful for first-time contributors.

**Acceptance criteria**
- short bullet list of expected behavior

**Reproduction steps / example**
- How to reproduce (if relevant)

**Suggested implementation notes**
- Files to edit
- Tests to add (example assertions)

**Labels:** `good first issue`, `help wanted` (optional), `tests`, `low pri`
```

### Help Wanted template
```
Title: [Help Wanted] Short description

**Problem or feature**
Summary of the problem and impact.

**Scope**
- Potential sub-tasks
- Related files/modules

**Implementation suggestions**
- High-level guidance; link to design decisions if any

**Testing and validation**
- Suggested tests and how to verify

**Labels:** `help wanted`, `api`, `tests`, `medium pri`
```

---

## PR Guidance & Checklist for contributors ✔️
- Create a focused branch and a single-issue-per-PR scope.
- Add/modify tests for your change.
- Run linters, formatters, and tests locally (`pytest`).
- Keep changes small and explain motivations in PR description.
- Link to the issue and include `Fixes #<issue-number>` when ready.

---

## Prioritization suggestions (maintainer notes)
- High priority: Fix `created_at` normalization (to avoid runtime CSV/export crashes).
- Medium priority: Tests & CI (improve contributor confidence).
- Lower priority: Pagination and persistent backend as roadmap items — help wanted but not blocking.

---

If you'd like, I can open PR-ready diffs for any of the Good First Issues (recommend starting with the `created_at` normalization and UUID import ID). I can also add example tests for the chosen issue.

*End of document.*
