import uuid
from datetime import UTC, datetime
from enum import StrEnum

from sqlmodel import JSON, Column, Field, SQLModel


class Tag(StrEnum):
    PYTHON = "Python"
    FAST_API = "FastAPI"
    JAVA = "Java"
    SPRING_BOOT = "Spring Boot"
    DOCKER = "Docker"
    PYTORCH = "PyTorch"
    KERAS = "Keras"


class Category(StrEnum):
    BACKEND = "Backend"
    DATA_SCIENCE = "Data Science"
    MACHINE_LEARNING = "Machine Learning"
    DEEP_LEARNING = "Deep Learning"
    WEB_DEVELOPMENT = "Web Development"


class BasePost(SQLModel):
    """Fields shared by the API input, API output and DB table models."""

    title: str
    content: str
    category: Category
    # SQLite has no list type, so tags are stored as a JSON column
    tags: list[Tag] = Field(default_factory=list, sa_column=Column(JSON))


class PostIn(BasePost):
    pass


class PostOut(BasePost):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class Post(BasePost, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid7, primary_key=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
