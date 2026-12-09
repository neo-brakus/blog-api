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


@router.get("/", response_model=list[PostOut])
def get_posts(
    session: SessionDep,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
) -> list[PostOut]:
    return db.get_posts(session, offset, limit)


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=PostOut)
def create_post(session: SessionDep, post_in: PostIn) -> PostOut:
    new_post = Post.model_validate(post_in)
    post_out = db.create_post(session, new_post)
    return post_out


@router.put("/{id}", response_model=PostOut)
def update_post(
    session: SessionDep,
    id: Annotated[uuid.UUID, Path(title="The ID of the post")],
    post_in: PostIn,
) -> PostOut:
    update_data = post_in.model_dump()
    updated_post = db.update_post(session, id, update_data)
    if updated_post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )
    return updated_post


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(
    session: SessionDep, id: Annotated[uuid.UUID, Path(title="The ID of the post")]
) -> None:
    if not db.delete_post(session, id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )


@router.get("/{id}", response_model=PostOut)
def get_post(
    session: SessionDep, id: Annotated[uuid.UUID, Path(title="The ID of the post")]
) -> PostOut:
    post_out = db.get_post(session, id)
    if post_out is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )
    return post_out
