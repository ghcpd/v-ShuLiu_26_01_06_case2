from __future__ import annotations

from collections import Counter

from fastapi import APIRouter

from ..db import task_store
from ..schemas import TaskStats


router = APIRouter()


@router.get("/", response_model=TaskStats)
def get_stats() -> TaskStats:
    tasks = task_store.list_tasks()

    total = len(tasks)
    completed = sum(1 for t in tasks if t.status == "completed")
    pending = sum(1 for t in tasks if t.status == "pending")
    in_progress = sum(1 for t in tasks if t.status == "in-progress")

    priority_counts = Counter(t.priority for t in tasks)

    # Ensure all priorities are present
    by_priority = {
        "low": priority_counts.get("low", 0),
        "medium": priority_counts.get("medium", 0),
        "high": priority_counts.get("high", 0),
    }

    return TaskStats(
        total=total,
        completed=completed,
        pending=pending,
        **{"in-progress": in_progress},
        by_priority=by_priority,
    )
