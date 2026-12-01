"""Tasks API: paginated task listing for the Chapter 5 lab."""

from typing import Annotated

from fastapi import FastAPI, Query

from .models import Task

DEFAULT_PAGE = 1
DEFAULT_SIZE = 50
MAX_SIZE = 100

app = FastAPI(title="Tasks API")
TASKS: list[Task] = [
    Task(id=i, title=f"Task {i}", completed=False) for i in range(1, 121)
]


def select_page(items: list[Task], page: int, size: int) -> list[Task]:
    """Return the 1-based ``page`` of ``items`` holding at most ``size`` entries.

    Pages past the end of ``items`` yield an empty list. Callers must pass
    ``page >= 1`` and ``size >= 1``; the HTTP layer enforces this with 422.
    """
    if page < 1 or size < 1:
        raise ValueError("page and size must be >= 1")
    start = (page - 1) * size
    return items[start : start + size]


@app.get("/tasks")
def list_tasks(
    page: Annotated[int, Query(ge=1, description="1-based page number")] = DEFAULT_PAGE,
    size: Annotated[
        int, Query(ge=1, le=MAX_SIZE, description="Items per page (1-100)")
    ] = DEFAULT_SIZE,
) -> list[Task]:
    """List tasks one page at a time (defaults: page=1, size=50)."""
    return select_page(TASKS, page, size)
