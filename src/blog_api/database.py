from sqlmodel import Session, SQLModel, create_engine, select
from .models.post import Category, Tag, Post # Do not remove this import, Post table will not be loaded otherwise
from pathlib import Path
from datetime import datetime, timezone
import uuid

BASE_DIR = Path(__file__).resolve().parent.parent.parent # Put database into root of project
sqlite_file_name = BASE_DIR / "post.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, echo=True, connect_args=connect_args)

def get_session():
    with Session(engine) as session:
        yield session

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def create_posts():
    posts = [
        Post(
            title="Getting Started with FastAPI and SQLModel",
            content="FastAPI and SQLModel make building modern, high-performance APIs a breeze. In this post, we explore setting up models and database tables cleanly.",
            category=Category.BACKEND,
            tags=[Tag.PYTHON, Tag.FAST_API, Tag.DOCKER],
        ),
        Post(
            title="Introduction to PyTorch for Deep Learning",
            content="Learn the fundamentals of tensors, autograd, and building your first neural network model using PyTorch and Python.",
            category=Category.DEEP_LEARNING,
            tags=[Tag.PYTHON, Tag.PYTORCH, Tag.KERAS],
        ),
        Post(
            title="Spring Boot vs FastAPI: A Backend Perspective",
            content="Comparing enterprise Java development with Spring Boot against modern asynchronous Python APIs with FastAPI.",
            category=Category.WEB_DEVELOPMENT,
            tags=[Tag.JAVA, Tag.SPRING_BOOT, Tag.PYTHON],
        ),
    ]

    with Session(engine) as session:
        for post in posts:
            session.add(post)
        session.commit()


def get_posts(session: Session, offset: int, limit: int) -> list[Post]:
    statement = select(Post).offset(offset).limit(limit)
    results = session.exec(statement)
    return list(results.all())

def get_post(session: Session, id: uuid.UUID) -> Post | None:
    # statement = select(Post).where(Post.id == id)
    # results = session.exec(statement)
    # return results.one_or_none()
    return session.get(Post, id)

def delete_post(session: Session, id: uuid.UUID) -> None:
    # statement = select(Post).where(Post.id == id)
    # results = session.exec(statement)
    # post = results.one_or_none()
    post = session.get(Post, id)
    
    if post is None:
        return None
    
    session.delete(post)
    session.commit()
    return post
    
def update_post(session: Session, id: uuid.UUID, update_data: dict) -> Post | None:
    # statement = select(Post).where(Post.id == id)
    # results = session.exec(statement)
    # post_db = results.one_or_none()
    post_db = session.get(Post, id)
        
    if post_db is None:
        return None
    
    post_db.sqlmodel_update(update_data)
    post_db.updated_at = datetime.now(timezone.utc)
    
    session.add(post_db)
    session.commit()
    session.refresh(post_db)
    return post_db

def create_post(session: Session, post: Post) -> Post:
    session.add(post)
    session.commit()
    session.refresh(post)
    return post

def main(): # Running as script creates the table with some data
    create_db_and_tables()
    create_posts()

if __name__ == "__main__":
    main()