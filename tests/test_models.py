from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy.dialects import sqlite
from sqlalchemy.exc import StatementError
from sqlmodel import Session

from blog_api.models import Category, Post
from blog_api.models.post import UTCDateTime


def test_aware_datetime_roundtrips_as_utc(session: Session):
    post = Post(
        title="t",
        content="c",
        category=Category.BACKEND,
        created_at=datetime(2026, 12, 10, 3, 58, tzinfo=timezone(timedelta(hours=1))),
    )
    session.add(post)
    session.commit()
    session.refresh(post)

    assert post.created_at.utcoffset() == timedelta(0)
    assert post.created_at.hour == 2  # converted from +01:00 to UTC


def test_naive_datetime_is_rejected(session: Session):
    post = Post(
        title="t",
        content="c",
        category=Category.BACKEND,
        created_at=datetime(2026, 12, 10, 3, 0),  # noqa: DTZ001
    )
    session.add(post)

    with pytest.raises(StatementError, match="Naive datetime"):
        session.commit()


def test_none_passes_through():
    column_type = UTCDateTime()
    dialect = sqlite.dialect()

    assert column_type.process_bind_param(None, dialect) is None
    assert column_type.process_result_value(None, dialect) is None
