from fastapi import APIRouter, HTTPException, status, Body, Query, Path
from typing import Annotated
from datetime import datetime
from blog_api.schemas.post import PostIn, PostOut

router = APIRouter(
    prefix="/posts",
    tags=["posts"],
    # TODO Add database dependency
    # dependencies=[Depends(database)],
)

posts = {}
id = 1

@router.get('/')
def get_posts():
    return posts

@router.post('/', status_code=status.HTTP_201_CREATED)
def create_post(post_in: PostIn) -> PostOut:
    global id, posts
    post = PostOut(**post_in.model_dump(), id=id, created_at=datetime.now(), updated_at=datetime.now())
    posts[id] = post
    id += 1
    return post

@router.put('/{id}')
def update_post(id: Annotated[int, Path(title="The ID of the post")], post_in: PostIn) -> PostOut:
    global posts
    if id not in posts:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    existing_post = posts[id]
    updated_post = PostOut(
        **post_in.model_dump(),
        id=id,
        created_at=existing_post.created_at,
        updated_at=datetime.now()
    )
    posts[id] = updated_post
    return updated_post

@router.delete('/{id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: Annotated[int, Path(title="The ID of the post")]) -> None:
    global posts
    if id not in posts:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    posts.pop(id)

@router.get('/{id}')
def get_post(id: Annotated[int, Path(title="The ID of the post")]) -> PostOut:
    global posts
    if id not in posts:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    post = posts[id]
    return post