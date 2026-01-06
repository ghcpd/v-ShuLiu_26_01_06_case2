from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional


@dataclass
class TaskModel:
    """Internal task representation used by the in-memory store.

    This is intentionally simple (no ORM) to keep the code approachable
    for first-time contributors.
    """

    id: str
    title: str
    description: str
    status: str  # 'pending' | 'in-progress' | 'completed'
    priority: str  # 'low' | 'medium' | 'high'
    created_at: datetime = field(default_factory=datetime.utcnow)
    due_date: Optional[date] = None

    def matches_status(self, status: Optional[str]) -> bool:
        if not status or status == "all":
            return True
        return self.status == status

    def matches_priority(self, priority: Optional[str]) -> bool:
        if not priority or priority == "all":
            return True
        return self.priority == priority

    def matches_query(self, query: Optional[str]) -> bool:
        if not query:
            return True
        q = query.lower()
        return q in self.title.lower() or q in self.description.lower()
