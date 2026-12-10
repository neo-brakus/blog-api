import uuid
from datetime import UTC, datetime
from enum import StrEnum

from sqlalchemy.engine import Dialect
from sqlalchemy.types import DateTime, TypeDecorator
from sqlmodel import JSON, Field, SQLModel


class UTCDateTime(TypeDecorator[datetime]):
    """Store datetimes as UTC and return them timezone-aware.

    SQLite drops tzinfo, so without this they come back naive.
    """

    impl = DateTime
    cache_ok = True

    def process_bind_param(
        self, value: datetime | None, dialect: Dialect
    ) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError("Naive datetime; use a timezone-aware value")
        return value.astimezone(UTC)

    def process_result_value(
        self, value: datetime | None, dialect: Dialect
    ) -> datetime | None:
        return None if value is None else value.replace(tzinfo=UTC)


def utc_now() -> datetime:
    return datetime.now(UTC)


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


TITLE_MAX_LENGTH = 200
CONTENT_MAX_LENGTH = 50_000


class BasePost(SQLModel):
    """Fields shared by the API input, API output and DB table models."""

    title: str = Field(min_length=1, max_length=TITLE_MAX_LENGTH)
    content: str = Field(min_length=1, max_length=CONTENT_MAX_LENGTH)
    category: Category
    # SQLite has no list type, so tags are stored as a JSON column
    tags: list[Tag] = Field(default_factory=list, sa_type=JSON)


class PostIn(BasePost):
    pass


class PostOut(BasePost):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class Post(BasePost, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid7, primary_key=True)
    created_at: datetime = Field(default_factory=utc_now, sa_type=UTCDateTime)
    updated_at: datetime = Field(default_factory=utc_now, sa_type=UTCDateTime)
