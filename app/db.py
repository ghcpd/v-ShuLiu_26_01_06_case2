from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Optional

from .models import TaskModel


class InMemoryTaskStore:
    """A very small in-memory task store.

    This is intentionally non-persistent so that contributors
    can focus on API and domain logic without needing a database.
    """

    def __init__(self) -> None:
        self._tasks: Dict[str, TaskModel] = {}

    def list_tasks(self) -> List[TaskModel]:
        return list(self._tasks.values())

    def get(self, task_id: str) -> Optional[TaskModel]:
        return self._tasks.get(task_id)

    def add(self, task: TaskModel) -> TaskModel:
        self._tasks[task.id] = task
        return task

    def update(self, task_id: str, **updates) -> Optional[TaskModel]:
        existing = self._tasks.get(task_id)
        if not existing:
            return None
        for key, value in updates.items():
            if value is not None and hasattr(existing, key):
                setattr(existing, key, value)
        # Make sure created_at is always a datetime
        if not isinstance(existing.created_at, datetime):
            existing.created_at = datetime.utcnow()
        return existing

    def delete(self, task_id: str) -> bool:
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False

    def clear(self) -> None:
        self._tasks.clear()


task_store = InMemoryTaskStore()
