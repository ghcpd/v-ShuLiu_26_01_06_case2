# Task Management API – Contributor Issues

This document identifies improvement opportunities classified as either **Good First Issue** (suitable for first-time contributors) or **Help Wanted** (moderately complex, requiring more architectural context).

---

## 🟢 Good First Issues

### 1. **Add Input Validation for Empty Search Query**
**Label:** `good first issue`  
**Area:** `app/routes/tasks.py`  
**Difficulty:** Beginner  
**Scope:** Single endpoint, isolated change

**Description:**
The `search` parameter in the `list_tasks()` endpoint accepts any string, including whitespace-only strings. This can cause unexpected filtering behavior.

**Current Code:**
```python
def matches_query(self, query: Optional[str]) -> bool:
    if not query:
        return True
    q = query.lower()
    return q in self.title.lower() or q in self.description.lower()
```

**Task:**
- Add validation to strip whitespace from the search query
- Return all tasks if the search query becomes empty after stripping
- Add or update tests to verify the behavior

**Why it's a Good First Issue:**
- Well-scoped to a single method
- Minimal risk (only affects search filtering)
- Clear expected outcome
- No architectural decisions needed

---

### 2. **Add Status Code Documentation to Task Endpoints**
**Label:** `good first issue`  
**Area:** `app/routes/tasks.py`  
**Difficulty:** Beginner  
**Scope:** Documentation/comments only

**Description:**
While the `create_task()` endpoint has `status_code=201`, other endpoints lack explicit status code documentation. Adding docstrings with expected responses improves API clarity.

**Current Code:**
Most endpoints lack detailed docstrings explaining HTTP status codes and error cases.

**Task:**
- Add docstrings to all CRUD endpoints in `tasks.py`
- Document HTTP status codes (200, 201, 204, 404, 400)
- Include brief descriptions of error scenarios

**Why it's a Good First Issue:**
- No code logic changes required
- Purely documentation/clarity improvement
- Helps future contributors understand the API contract
- Risk: None (documentation-only)

---

### 3. **Improve Task ID Generation Strategy**
**Label:** `good first issue`  
**Area:** `app/routes/tasks.py`  
**Difficulty:** Beginner  
**Scope:** Single method

**Description:**
The current task ID generation uses a timestamp-based microsecond approach, which works but is non-standard. Using a UUID would be more robust and industry-standard.

**Current Code:**
```python
task_id = str(int(datetime.utcnow().timestamp() * 1_000_000))
```

**Task:**
- Replace the timestamp-based ID generation with `uuid.uuid4()`
- Update imports to include `uuid`
- Add a comment explaining why UUIDs are preferred
- Verify existing tests still pass

**Why it's a Good First Issue:**
- Single-line change in one location
- No architectural impact
- Standard best practice in web APIs
- Clear improvement with low risk

---

### 4. **Add Constants File for Magic Strings**
**Label:** `good first issue`  
**Area:** Code quality / refactoring  
**Difficulty:** Beginner  
**Scope:** Create new file, update imports

**Description:**
Magic strings like `"pending"`, `"in-progress"`, `"completed"`, `"low"`, `"medium"`, `"high"` are repeated throughout the codebase. Centralizing them improves maintainability.

**Current Issues:**
- Status and priority strings defined in multiple places
- No single source of truth for valid values
- Harder to maintain if values change

**Task:**
- Create `app/constants.py` with:
  ```python
  TASK_STATUSES = ("pending", "in-progress", "completed")
  TASK_PRIORITIES = ("low", "medium", "high")
  ```
- Update `schemas.py` to reference these constants (if possible with Pydantic Literal)
- Add comment documenting the purpose

**Why it's a Good First Issue:**
- Straightforward file creation
- Improves code maintainability
- No complex logic or architecture changes
- Self-contained refactor

---

### 5. **Fix CSV Export: Empty Due Date Handling**
**Label:** `good first issue`  
**Area:** `app/routes/export.py`  
**Difficulty:** Beginner  
**Scope:** Single CSV export method

**Description:**
The CSV export handles missing `due_date` with an empty string, which is correct, but the code is inconsistent with potential null handling in other exports.

**Current Code:**
```python
t.due_date.isoformat() if t.due_date else "",
```

**Task:**
- Verify null handling is consistent across JSON and CSV exports
- Add a comment explaining the null-handling strategy
- Consider adding a helper function if repeated across formats

**Why it's a Good First Issue:**
- Minimal code changes
- Improves code consistency
- Low risk (already working correctly)
- Good introduction to export functionality

---

### 6. **Add Error Handling for Malformed Import Payload**
**Label:** `good first issue`  
**Area:** `app/routes/export.py` (import endpoint)  
**Difficulty:** Beginner  
**Scope:** Single endpoint

**Description:**
The `import_json()` endpoint assumes valid `TaskCreate` payloads but lacks explicit error handling for edge cases.

**Current Code:**
```python
@router.post("/import", response_model=List[TaskRead])
def import_json(payload: ImportTasksRequest) -> List[TaskRead]:
    imported_tasks: List[TaskRead] = []
    for task in payload.tasks:
        # ... no try/catch for individual task failures
```

**Task:**
- Add validation to ensure the import list is not empty
- Add error handling for tasks that fail to import
- Return appropriate HTTP status code (e.g., 400 for empty payload)
- Add a docstring explaining validation rules

**Why it's a Good First Issue:**
- Single endpoint modification
- Clear validation rules
- Improves API robustness
- Good practice for error handling

---

## 🟡 Help Wanted

### 1. **Refactor TaskRead Conversion Logic (DRY Principle)**
**Label:** `help wanted`  
**Area:** `app/routes/tasks.py` and `app/routes/export.py`  
**Difficulty:** Intermediate  
**Scope:** Cross-module refactoring

**Description:**
The conversion from `TaskModel` to `TaskRead` is repeated 6+ times across different route handlers:
- `list_tasks()` – creates TaskRead for each task
- `create_task()` – creates TaskRead for new task
- `get_task()` – creates TaskRead for single task
- `update_task()` – creates TaskRead for updated task
- `export_json()` – creates TaskRead for each task
- `import_json()` – creates TaskRead for each imported task

This violates DRY and creates maintenance burden.

**Task:**
- Create a helper function: `def task_model_to_read(model: TaskModel) -> TaskRead:`
- Move the conversion logic into this function
- Update all 6+ call sites to use the helper
- Add type hints and docstring

**Why it's Help Wanted (not Good First Issue):**
- Requires understanding multiple modules and endpoints
- Changes affect 6+ locations across 3 files
- Moderate risk of breaking endpoints if done incorrectly
- Needs coordination to test all affected paths
- Good for someone familiar with the entire codebase

---

### 2. **Fix Type Handling in Import Function**
**Label:** `help wanted`  
**Area:** `app/routes/export.py`  
**Difficulty:** Intermediate  
**Scope:** Data consistency, type safety

**Description:**
The `import_json()` function has a critical bug: it sets `created_at` to an ordinal (integer) instead of a datetime:

```python
created_at=task.due_date and task.due_date.toordinal()  # BUG: Returns int, not datetime
or None,
```

This causes type mismatches and relies on the `db.py` layer to "normalize" invalid data, which is fragile.

**Current Issues:**
- `created_at` should always be a datetime, but import sets it to `int | None`
- The database layer has a workaround: `if not isinstance(existing.created_at, datetime): ...`
- Unclear semantics: should imported tasks use `created_at` from payload or current time?
- No validation that `created_at` is reasonable

**Task:**
- **Decision:** Clarify business logic:
  - Should `created_at` be explicitly provided in import payload?
  - Or should imported tasks always get current timestamp?
- **Implementation:** Fix the type assignment to use proper datetime
- **Testing:** Add tests for import with and without explicit `created_at`
- **Documentation:** Clarify import semantics in docstring

**Why it's Help Wanted:**
- Requires architectural decision about import semantics
- Type safety issue affecting data consistency
- Needs to coordinate changes across `export.py` and potentially `schemas.py`
- Testing required across import/export flows
- Good learning opportunity for understanding data flow

---

### 3. **Add Pagination to List Tasks Endpoint**
**Label:** `help wanted`  
**Area:** `app/routes/tasks.py`  
**Difficulty:** Intermediate  
**Scope:** API design, endpoint modification

**Description:**
The `list_tasks()` endpoint returns all tasks regardless of count. For APIs with large datasets, this causes performance issues and network overhead.

**Current Code:**
```python
@router.get("/", response_model=List[TaskRead])
def list_tasks(...) -> List[TaskRead]:
    tasks = task_store.list_tasks()  # Returns ALL tasks
    # ... filtering and sorting
    return filtered  # No pagination
```

**Task:**
- Add optional `skip` and `limit` query parameters (standard pagination pattern)
- Update response model to include total count: `class PaginatedTasksResponse(BaseModel): total: int; items: List[TaskRead]`
- Apply pagination after filtering and sorting
- Add reasonable defaults (e.g., `limit=50`, `max_limit=100`)
- Update tests and API documentation

**Why it's Help Wanted:**
- Requires API design decisions (pagination style: offset/limit vs cursor)
- Changes endpoint response structure (breaking API change)
- Affects all consumers of the endpoint
- Needs coordination with potential frontend changes
- Moderate complexity for someone unfamiliar with the codebase

---

### 4. **Add Comprehensive Input Validation Layer**
**Label:** `help wanted`  
**Area:** `app/schemas.py`, `app/models.py`  
**Difficulty:** Intermediate to Advanced  
**Scope:** Cross-module enhancement

**Description:**
Input validation is minimal and scattered. The codebase lacks:
- Custom validators for business rules
- Due date validation (e.g., due date should not be in the past)
- Task title uniqueness checks (if required)
- Priority/status enum validation (currently relies on Pydantic Literal)
- Dependency validation (e.g., can't delete completed high-priority tasks?)

**Current State:**
- Only basic Pydantic validators (min/max length)
- No business logic validation
- No constraints on state transitions

**Task:**
- Add Pydantic `validator` decorators for:
  - Due date must be future date (if set)
  - Title must not be only whitespace
  - Additional domain-specific rules
- Create validation error messages that guide API users
- Document validation rules in API docs
- Add comprehensive tests for each validation rule

**Why it's Help Wanted:**
- Requires understanding business requirements
- Validation logic spans multiple schemas
- Need to define and test business rules
- Affects error responses and API contract
- Good scope for collaborative design discussion

---

### 5. **Implement Proper Error Response Structure**
**Label:** `help wanted`  
**Area:** `app/main.py`, all route files  
**Difficulty:** Intermediate  
**Scope:** API-wide improvement

**Description:**
Error responses use FastAPI's default HTTPException, which lacks consistency and detailed error information. Implementing a standardized error response improves API usability.

**Current State:**
```python
raise HTTPException(status_code=404, detail="Task not found")
```

**Issues:**
- No error codes for programmatic handling
- No request correlation/tracing IDs
- No timestamp on errors
- Inconsistent error detail messages across endpoints
- No validation error detail structure

**Task:**
- Define standard error response schema:
  ```python
  class ErrorResponse(BaseModel):
      status: int
      message: str
      error_code: str  # e.g., "TASK_NOT_FOUND"
      timestamp: datetime
      request_id: Optional[str] = None  # For tracking
  ```
- Create custom exception class extending HTTPException
- Add exception handlers in `main.py` to format all errors consistently
- Update all error raises to use the new exception
- Add error codes to documentation

**Why it's Help Wanted:**
- API-wide change requiring coordination
- Needs custom FastAPI exception handling
- Affects error response contract
- Testing required across all error scenarios
- Benefits from architectural discussion

---

### 6. **Implement Async/Await Support**
**Label:** `help wanted`  
**Area:** All route files  
**Difficulty:** Advanced  
**Scope:** Codebase-wide refactoring

**Description:**
All route handlers are synchronous. FastAPI supports async endpoints, which would:
- Allow concurrent request handling
- Support non-blocking I/O for future database operations
- Improve scalability

**Current Code:**
```python
def list_tasks(...) -> List[TaskRead]:  # Synchronous
    ...

def create_task(...) -> TaskRead:  # Synchronous
    ...
```

**Task:**
- Convert all route handlers to `async def`
- Ensure task store access works correctly with async
- Add task store async variants (e.g., `async def add()`)
- Test concurrent request handling
- Update documentation with async patterns
- Consider adding dependency injection for async resources

**Why it's Help Wanted:**
- Advanced Python async/await patterns needed
- Affects every route handler (large scope)
- Requires understanding FastAPI's async handling
- Testing needs to verify concurrency safety
- Good for contributor with async experience

---

### 7. **Add Comprehensive Logging Throughout**
**Label:** `help wanted`  
**Area:** All modules  
**Difficulty:** Intermediate  
**Scope:** Operational improvement

**Description:**
The codebase has no logging. Adding structured logging helps with debugging, monitoring, and understanding system behavior.

**Current State:**
- No log statements anywhere
- No way to trace request flow
- Difficult to debug issues in production

**Task:**
- Import Python's `logging` module or use `structlog` for structured logging
- Add log statements at key points:
  - Task creation/update/deletion
  - Import/export operations
  - Filtering/sorting operations
  - Error conditions
- Include relevant context (task IDs, user actions, etc.)
- Add configuration for log levels
- Document logging strategy

**Why it's Help Wanted:**
- Requires decisions about logging library and format
- Touches many files and functions
- Needs to define what's worth logging
- Benefits from discussion on verbosity level
- Good for someone experienced with observability

---

### 8. **Refactor Sort Logic into Dedicated Module**
**Label:** `help wanted`  
**Area:** `app/routes/tasks.py`  
**Difficulty:** Intermediate  
**Scope:** Code organization

**Description:**
The sorting logic in `list_tasks()` is complex and hard to test:

```python
def sort_key(task: TaskModel):
    if sort_by == "title":
        return task.title.lower()
    if sort_by == "status":
        return task.status
    if sort_by == "priority":
        priority_order = {"low": 1, "medium": 2, "high": 3}
        return priority_order.get(task.priority, 0)
    return task.created_at
```

**Issues:**
- Embedded in endpoint logic
- Hard to test independently
- Priority ordering is magic dictionary
- Difficult to extend with new sort fields

**Task:**
- Create `app/sorting.py` with sort strategies
- Define sortable field mappings
- Implement separate sort key functions
- Update `list_tasks()` to use sorting module
- Add unit tests for each sort strategy
- Document sortable fields

**Why it's Help Wanted:**
- Moderate refactoring across files
- Requires good code organization sense
- Needs to maintain backward compatibility
- Testing required across existing endpoints

---

## Summary Table

| Issue | Type | Difficulty | Risk | Scope |
|-------|------|-----------|------|-------|
| Add input validation for search | Good First | Beginner | Low | 1 method |
| Status code documentation | Good First | Beginner | None | Documentation |
| Improve task ID generation | Good First | Beginner | Low | 1 line |
| Add constants file | Good First | Beginner | Low | New file |
| Fix CSV export consistency | Good First | Beginner | Low | 1 method |
| Add import validation | Good First | Beginner | Low | 1 endpoint |
| Refactor TaskRead conversion | Help Wanted | Intermediate | Medium | 6+ locations |
| Fix type handling in import | Help Wanted | Intermediate | Medium | Data consistency |
| Add pagination | Help Wanted | Intermediate | High | API design |
| Add validation layer | Help Wanted | Intermediate | Medium | Cross-module |
| Standardize error responses | Help Wanted | Intermediate | High | API-wide |
| Implement async/await | Help Wanted | Advanced | High | Entire codebase |
| Add comprehensive logging | Help Wanted | Intermediate | Low | All modules |
| Refactor sort logic | Help Wanted | Intermediate | Medium | Code organization |

---

## Recommendations for Contributors

**For first-time contributors starting with Good First Issues:**
1. Start with **issue #3** (ID generation) – simplest change
2. Then **issue #1** (search validation) – learn endpoint logic
3. Then **issue #4** (constants file) – learn project structure
4. Then **issue #2** (documentation) – improve API clarity

**For experienced contributors ready for Help Wanted:**
- Start with **issue #1** (TaskRead refactor) – improves DRY, affects multiple endpoints
- Then **issue #2** (import type fix) – data consistency lesson
- Then **issue #3** (pagination) – major API design discussion
