from sqlmodel import Session, select

from blog_api.models import Category, Post, PostIn, Tag

SEED_POSTS = [
    PostIn(
        title="Getting Started with FastAPI and SQLModel",
        content="FastAPI and SQLModel make building modern, high-performance APIs a breeze. In this post, we explore setting up models and database tables cleanly.",
        category=Category.BACKEND,
        tags=[Tag.PYTHON, Tag.FAST_API, Tag.DOCKER],
    ),
    PostIn(
        title="Introduction to PyTorch for Deep Learning",
        content="Learn the fundamentals of tensors, autograd, and building your first neural network model using PyTorch and Python.",
        category=Category.DEEP_LEARNING,
        tags=[Tag.PYTHON, Tag.PYTORCH, Tag.KERAS],
    ),
    PostIn(
        title="Spring Boot vs FastAPI: A Backend Perspective",
        content="Comparing enterprise Java development with Spring Boot against modern asynchronous Python APIs with FastAPI.",
        category=Category.WEB_DEVELOPMENT,
        tags=[Tag.JAVA, Tag.SPRING_BOOT, Tag.PYTHON],
    ),
]


def seed_posts(session: Session) -> list[Post]:
    """Insert the sample posts. Returns the new posts, or [] if any already exist."""
    if session.exec(select(Post).limit(1)).first() is not None:
        return []
    posts = [Post.model_validate(post) for post in SEED_POSTS]
    session.add_all(posts)
    session.commit()
    return posts
