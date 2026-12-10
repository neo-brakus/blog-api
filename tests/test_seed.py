from sqlmodel import Session, col, select

from blog_api.models import Post, PostIn
from blog_api.seed import SEED_POSTS, seed_posts


def test_seed_posts(session: Session):
    posts = seed_posts(session)
    stored = session.exec(select(Post).order_by(col(Post.id))).all()
    assert stored == posts
    assert [PostIn.model_validate(p) for p in stored] == SEED_POSTS


def test_seed_posts_is_idempotent(session: Session):
    seed_posts(session)
    assert seed_posts(session) == []
    assert len(session.exec(select(Post)).all()) == len(SEED_POSTS)
