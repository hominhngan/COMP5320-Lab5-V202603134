"""Pagination contract tests for GET /tasks (positive, boundary and invalid cases)."""

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from tasks_api.app import TASKS, app, select_page

client = TestClient(app)


def ids(response: Response) -> list[int]:
    # This helper assumes a successful JSON response.
    return [task["id"] for task in response.json()]


def test_default_page_returns_first_50() -> None:
    response = client.get("/tasks")
    assert response.status_code == 200
    assert ids(response) == list(range(1, 51))


def test_first_page_with_size_20_returns_1_to_20() -> None:
    response = client.get("/tasks?page=1&size=20")
    assert response.status_code == 200
    assert ids(response) == list(range(1, 21))


def test_second_page_returns_21_to_40() -> None:
    response = client.get("/tasks?page=2&size=20")
    assert response.status_code == 200
    assert ids(response) == list(range(21, 41))


def test_last_partial_page_returns_101_to_120() -> None:
    response = client.get("/tasks?page=3&size=50")
    assert response.status_code == 200
    assert ids(response) == list(range(101, 121))


def test_out_of_range_page_returns_empty_list() -> None:
    response = client.get("/tasks?page=4&size=50")
    assert response.status_code == 200
    assert response.json() == []


def test_max_size_boundary_is_accepted() -> None:
    response = client.get("/tasks?size=100")
    assert response.status_code == 200
    assert ids(response) == list(range(1, 101))


def test_task_payload_shape() -> None:
    response = client.get("/tasks?page=1&size=1")
    assert response.json() == [{"id": 1, "title": "Task 1", "completed": False}]


def test_page_zero_rejected() -> None:
    response = client.get("/tasks?page=0")
    assert response.status_code == 422


@pytest.mark.parametrize(
    "query",
    ["page=-1", "size=0", "size=101", "page=abc", "size=1.5"],
)
def test_invalid_query_rejected(query: str) -> None:
    response = client.get(f"/tasks?{query}")
    assert response.status_code == 422


@pytest.mark.parametrize(("page", "size"), [(0, 10), (1, 0)])
def test_select_page_rejects_invalid_arguments(page: int, size: int) -> None:
    with pytest.raises(ValueError):
        select_page(TASKS, page, size)
