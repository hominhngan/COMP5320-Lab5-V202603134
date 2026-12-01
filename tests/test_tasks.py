"""Starter tests: these expose defects but do not cover all boundary cases."""

from fastapi.testclient import TestClient
from httpx import Response

from tasks_api.app import app

client = TestClient(app)


def ids(response: Response) -> list[int]:
    # This helper assumes a successful JSON response.
    return [task["id"] for task in response.json()]


def test_default_page_returns_first_50():
    response = client.get("/tasks")
    assert response.status_code == 200
    assert ids(response) == list(range(1, 51))


def test_second_page_returns_21_to_40():
    response = client.get("/tasks?page=2&size=20")
    assert response.status_code == 200
    assert ids(response) == list(range(21, 41))


def test_page_zero_rejected():
    response = client.get("/tasks?page=0")
    assert response.status_code == 422
