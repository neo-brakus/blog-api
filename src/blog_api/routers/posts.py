import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlmodel import Session

from blog_api import database as db
from blog_api.models import Post, PostIn, PostOut

router = APIRouter(
    prefix="/posts",
    tags=["posts"],
)

# Session dependency required for database operations
SessionDep = Annotated[Session, Depends(db.get_session)]
PostId = Annotated[uuid.UUID, Path(title="The ID of the post")]


def post_not_found() -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")


@router.get("/")
def get_posts(
    session: SessionDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
) -> list[PostOut]:
    return [
        PostOut.model_validate(post) for post in db.get_posts(session, offset, limit)
    ]


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_post(session: SessionDep, post_in: PostIn) -> PostOut:
    post = Post.model_validate(post_in)
    created_post = db.create_post(session, post)
    return PostOut.model_validate(created_post)


@router.put("/{post_id}")
def update_post(session: SessionDep, post_id: PostId, post_in: PostIn) -> PostOut:
    post = db.update_post(session, post_id, post_in)
    if post is None:
        raise post_not_found()
    return PostOut.model_validate(post)


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(session: SessionDep, post_id: PostId) -> None:
    if not db.delete_post(session, post_id):
        raise post_not_found()


@router.get("/{post_id}")
def get_post(session: SessionDep, post_id: PostId) -> PostOut:
    post = db.get_post(session, post_id)
    if post is None:
        raise post_not_found()
    return PostOut.model_validate(post)
