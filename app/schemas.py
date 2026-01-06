from __future__ import annotations

from datetime import datetime, date
from typing import Optional, Literal, List, Dict

from pydantic import BaseModel, Field


StatusLiteral = Literal["pending", "in-progress", "completed"]
PriorityLiteral = Literal["low", "medium", "high"]
SortFieldLiteral = Literal["created_at", "title", "status", "priority"]


class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field("", max_length=2_000)
    status: StatusLiteral = "pending"
    priority: PriorityLiteral = "medium"
    due_date: Optional[date] = None


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2_000)
    status: Optional[StatusLiteral] = None
    priority: Optional[PriorityLiteral] = None
    due_date: Optional[date] = None


class TaskRead(TaskBase):
    id: str
    created_at: datetime

    class Config:
        orm_mode = True


class TaskStats(BaseModel):
    total: int
    completed: int
    pending: int
    in_progress: int = Field(..., alias="in-progress")
    by_priority: Dict[PriorityLiteral, int]

    class Config:
        allow_population_by_field_name = True


class TasksExport(BaseModel):
    tasks: List[TaskRead]


class ImportTasksRequest(BaseModel):
    tasks: List[TaskCreate]
