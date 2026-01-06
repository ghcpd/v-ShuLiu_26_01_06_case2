from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query

from ..db import task_store
from ..models import TaskModel
from ..schemas import (
    TaskCreate,
    TaskUpdate,
    TaskRead,
    StatusLiteral,
    PriorityLiteral,
    SortFieldLiteral,
)


router = APIRouter()


@router.get("/", response_model=List[TaskRead])
def list_tasks(
    status: Optional[StatusLiteral] = Query("all", description="Filter by status"),
    priority: Optional[PriorityLiteral] = Query("all", description="Filter by priority"),
    search: Optional[str] = Query(None, description="Search in title and description"),
    sort_by: SortFieldLiteral = Query(
        "created_at",
        description="Sort field: created_at | title | status | priority",
    ),
    descending: bool = Query(True, description="Sort descending if true"),
) -> List[TaskRead]:
    tasks = task_store.list_tasks()

    # Filtering
    filtered = [
        t
        for t in tasks
        if t.matches_status(status) and t.matches_priority(priority) and t.matches_query(search)
    ]

    # Sorting
    def sort_key(task: TaskModel):
        if sort_by == "title":
            return task.title.lower()
        if sort_by == "status":
            return task.status
        if sort_by == "priority":
            priority_order = {"low": 1, "medium": 2, "high": 3}
            return priority_order.get(task.priority, 0)
        return task.created_at

    filtered.sort(key=sort_key, reverse=descending)

    return [
        TaskRead(
            id=t.id,
            title=t.title,
            description=t.description,
            status=t.status,  # type: ignore[arg-type]
            priority=t.priority,  # type: ignore[arg-type]
            created_at=t.created_at,
            due_date=t.due_date,
        )
        for t in filtered
    ]


@router.post("/", response_model=TaskRead, status_code=201)
def create_task(payload: TaskCreate) -> TaskRead:
    task_id = str(int(datetime.utcnow().timestamp() * 1_000_000))
    model = TaskModel(
        id=task_id,
        title=payload.title,
        description=payload.description,
        status=payload.status,
        priority=payload.priority,
        created_at=datetime.utcnow(),
        due_date=payload.due_date,
    )
    task_store.add(model)
    return TaskRead(
        id=model.id,
        title=model.title,
        description=model.description,
        status=model.status,  # type: ignore[arg-type]
        priority=model.priority,  # type: ignore[arg-type]
        created_at=model.created_at,
        due_date=model.due_date,
    )


@router.get("/{task_id}", response_model=TaskRead)
def get_task(task_id: str) -> TaskRead:
    task = task_store.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskRead(
        id=task.id,
        title=task.title,
        description=task.description,
        status=task.status,  # type: ignore[arg-type]
        priority=task.priority,  # type: ignore[arg-type]
        created_at=task.created_at,
        due_date=task.due_date,
    )


@router.patch("/{task_id}", response_model=TaskRead)
def update_task(task_id: str, payload: TaskUpdate) -> TaskRead:
    existing = task_store.get(task_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Task not found")

    updates = payload.dict(exclude_unset=True)
    updated = task_store.update(task_id, **updates)
    assert updated is not None

    return TaskRead(
        id=updated.id,
        title=updated.title,
        description=updated.description,
        status=updated.status,  # type: ignore[arg-type]
        priority=updated.priority,  # type: ignore[arg-type]
        created_at=updated.created_at,
        due_date=updated.due_date,
    )


@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: str) -> None:
    deleted = task_store.delete(task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Task not found")
