from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routes import tasks, stats, export


app = FastAPI(
    title="Task Management API",
    description=(
        "Backend API for a simple task management application exposed over HTTP APIs."
    ),
    version="0.1.0",
)

# Simple CORS setup so a frontend running on localhost can call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(tasks.router, prefix="/tasks", tags=["tasks"])
app.include_router(stats.router, prefix="/stats", tags=["stats"])
app.include_router(export.router, prefix="/export", tags=["export"])
