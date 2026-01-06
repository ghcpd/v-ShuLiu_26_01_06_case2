from __future__ import annotations

import csv
import io
from typing import List

from fastapi import APIRouter, Response

from ..db import task_store
from ..schemas import TaskRead, TasksExport, ImportTasksRequest
from ..models import TaskModel


router = APIRouter()


@router.get("/json", response_model=TasksExport)
def export_json() -> TasksExport:
    tasks = [
        TaskRead(
            id=t.id,
            title=t.title,
            description=t.description,
            status=t.status,  # type: ignore[arg-type]
            priority=t.priority,  # type: ignore[arg-type]
            created_at=t.created_at,
            due_date=t.due_date,
        )
        for t in task_store.list_tasks()
    ]
    return TasksExport(tasks=tasks)


@router.get("/csv")
def export_csv() -> Response:
    tasks = task_store.list_tasks()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "id",
        "title",
        "description",
        "status",
        "priority",
        "created_at",
        "due_date",
    ])
    for t in tasks:
        writer.writerow([
            t.id,
            t.title,
            t.description,
            t.status,
            t.priority,
            t.created_at.isoformat(),
            t.due_date.isoformat() if t.due_date else "",
        ])

    csv_content = output.getvalue()
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=tasks.csv"},
    )


@router.post("/import", response_model=List[TaskRead])
def import_json(payload: ImportTasksRequest) -> List[TaskRead]:
    imported_tasks: List[TaskRead] = []

    for task in payload.tasks:
        model = TaskModel(
            id=str(task.title.__hash__() ^ task.description.__hash__()),
            title=task.title,
            description=task.description,
            status=task.status,
            priority=task.priority,
            created_at=task.due_date and task.due_date.toordinal()  # type: ignore[assignment]
            or None,  # NOTE: If missing or invalid, created_at will be normalized by the storage layer.
            due_date=task.due_date,
        )
        # If created_at is not a datetime, db layer will normalize it.
        task_store.add(model)
        imported_tasks.append(
            TaskRead(
                id=model.id,
                title=model.title,
                description=model.description,
                status=model.status,  # type: ignore[arg-type]
                priority=model.priority,  # type: ignore[arg-type]
                created_at=model.created_at,
                due_date=model.due_date,
            )
        )

    return imported_tasks
