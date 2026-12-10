import uuid
from collections.abc import Generator
from datetime import UTC, datetime
from pathlib import Path

from sqlmodel import Session, SQLModel, col, create_engine, select

from blog_api.models import Post, PostIn
from blog_api.seed import seed_posts

BASE_DIR = (
    Path(__file__).resolve().parent.parent.parent
)  # Put database into root of project
sqlite_file_name = BASE_DIR / "post.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, echo=True, connect_args=connect_args)


def get_session() -> Generator[Session]:
    with Session(engine) as session:
        yield session


def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(engine)


def get_posts(session: Session, offset: int, limit: int) -> list[Post]:
    statement = select(Post).order_by(col(Post.id)).offset(offset).limit(limit)
    results = session.exec(statement)
    return list(results.all())


def get_post(session: Session, post_id: uuid.UUID) -> Post | None:
    return session.get(Post, post_id)


def delete_post(session: Session, post_id: uuid.UUID) -> bool:
    post = session.get(Post, post_id)

    if post is None:
        return False

    session.delete(post)
    session.commit()
    return True


def update_post(session: Session, post_id: uuid.UUID, post_in: PostIn) -> Post | None:
    post_db = session.get(Post, post_id)
    if post_db is None:
        return None

    post_db.sqlmodel_update(post_in.model_dump())
    post_db.updated_at = datetime.now(UTC)

    session.add(post_db)
    session.commit()
    session.refresh(post_db)
    return post_db


def create_post(session: Session, post: Post) -> Post:
    session.add(post)
    session.commit()
    session.refresh(post)

    return post


def main() -> None:  # Creates tables and seeds sample data when run directly
    create_db_and_tables()
    with Session(engine) as session:
        seed_posts(session)


if __name__ == "__main__":
    main()
