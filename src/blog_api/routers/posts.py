from fastapi import APIRouter, Depends, HTTPException, status, Path, Query
from sqlmodel import Session, select
from typing import Annotated
from datetime import datetime, timezone
import uuid
from ..models import PostIn, PostOut, Post
from .. import database as db

router = APIRouter(
    prefix="/posts",
    tags=["posts"],
)


SessionDep = Annotated[Session, Depends(db.get_session)]

@router.get('/', response_model=list[PostOut])
def get_posts(session: SessionDep, offset: int = 0, limit: int = Query(default=100, le=100)) -> list[PostOut]:
    return db.get_posts(session, offset, limit)

@router.post('/', status_code=status.HTTP_201_CREATED, response_model=PostOut)
def create_post(post_in: PostIn, session: SessionDep) -> PostOut:
    new_post = Post(**post_in.model_dump())
    post_out = db.create_post(session, new_post)
    return post_out

@router.put('/{id}', response_model=PostOut)
def update_post(id: Annotated[uuid.UUID, Path(title="The ID of the post")], post_in: PostIn, session: SessionDep) -> PostOut:
    update_data = post_in.model_dump(exclude_unset=True)
    updated_post = db.update_post(session, id, update_data)
    if updated_post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    return updated_post

@router.delete('/{id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: Annotated[uuid.UUID, Path(title="The ID of the post")], session: SessionDep) -> None:
    post_out = db.delete_post(session, id)
    if post_out is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    return None

@router.get('/{id}', response_model=PostOut)
def get_post(id: Annotated[uuid.UUID, Path(title="The ID of the post")], session: SessionDep) -> PostOut:
    post_out = db.get_post(session, id)
    if post_out is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    return post_out