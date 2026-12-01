"""Task response model."""

from pydantic import BaseModel


class Task(BaseModel):
    id: int
    title: str
    completed: bool
