"""Intentionally defective Tasks API starter: repair without weakening checks."""

from typing import List

from fastapi import FastAPI

from .models import Task

app = FastAPI(title="Tasks API")
TASKS: list[Task] = [
    Task(id=i, title=f"Task {i}", completed=False) for i in range(1, 121)
]


def select_page(items: list[Task], page: int, size: int) -> list[Task]:
    if page < 1:
        return None  # Wrong declared return type: strict mypy should reject.
    start = page * size  # Off by one page: page 1 starts at index 'size'.
    return items[start : start + size]


@app.get("/tasks")
def list_tasks(page: int = 1, size: int = 50) -> list[Task]:
    # No Query bounds: page=0 and size=101 are not rejected with HTTP 422.
    return select_page(TASKS, page, size)
