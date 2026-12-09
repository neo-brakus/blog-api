import uuid
from datetime import UTC, datetime
from pathlib import Path

from sqlmodel import Session, SQLModel, create_engine, select

from blog_api.models.post import Post
from blog_api.seed import seed_posts

BASE_DIR = (
    Path(__file__).resolve().parent.parent.parent
)  # Put database into root of project
sqlite_file_name = BASE_DIR / "post.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, echo=True, connect_args=connect_args)


def get_session():
    with Session(engine) as session:
        yield session


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_posts(session: Session, offset: int, limit: int) -> list[Post]:
    statement = select(Post).offset(offset).limit(limit)
    results = session.exec(statement)
    return list(results.all())


def get_post(session: Session, id: uuid.UUID) -> Post | None:
    # statement = select(Post).where(Post.id == id)
    # results = session.exec(statement)
    # return results.one_or_none()
    return session.get(Post, id)


def delete_post(session: Session, id: uuid.UUID) -> bool:
    # statement = select(Post).where(Post.id == id)
    # results = session.exec(statement)
    # post = results.one_or_none()
    post = session.get(Post, id)

    if post is None:
        return False

    session.delete(post)
    session.commit()
    return True


def update_post(session: Session, id: uuid.UUID, update_data: dict) -> Post | None:
    # statement = select(Post).where(Post.id == id)
    # results = session.exec(statement)
    # post_db = results.one_or_none()
    post_db = session.get(Post, id)

    if post_db is None:
        return None

    post_db.sqlmodel_update(update_data)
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


def main():  # Running as script creates the table with some data
    create_db_and_tables()
    with Session(engine) as session:
        seed_posts(session)


if __name__ == "__main__":
    main()
