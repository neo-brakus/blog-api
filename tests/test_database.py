from sqlmodel import Session, select

from blog_api import database
from blog_api.models import Post
from blog_api.seed import SEED_POSTS


def test_get_session_yields_session(patched_engine):
    gen = database.get_session()
    assert isinstance(next(gen), Session)
    gen.close()


def test_main_creates_tables_and_seeds(engine, patched_engine):
    database.main()
    with Session(engine) as session:
        assert len(session.exec(select(Post)).all()) == len(SEED_POSTS)
