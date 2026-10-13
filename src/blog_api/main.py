from fastapi import FastAPI, HTTPException, Request, Response, status, Body, Query, Path
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from typing import Annotated
from enum import StrEnum
from pydantic import BaseModel
from datetime import datetime

class Tag(StrEnum):
    PYTHON = 'Python'
    FAST_API = 'FastAPI'
    JAVA = 'Java'
    SPRING_BOOT = 'Spring Boot'
    DOCKER = 'Docker'
    PYTORCH = 'PyTorch'
    KERAS = 'Keras'

class Category(StrEnum):
    BACKEND = 'Backend'
    DATA_SCIENCE = 'Data Science'
    MACHINE_LEARNING = 'Machine Learning'
    DEEP_LEARNING = 'Deep Learning'
    WEB_DEVELOPMENT = 'Web Development'

class PostIn(BaseModel):
    title: str
    content: str
    category: Category
    tags: list[Tag]

class PostOut(PostIn):
    id: int
    created_at: datetime
    updated_at: datetime

posts = {}
id = 1

app = FastAPI()

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content=jsonable_encoder({"detail": exc.errors(), "body": exc.body}),
    )  

@app.get('/posts')
def get_posts():
    return posts

@app.post('/posts', status_code=status.HTTP_201_CREATED)
def create_post(post_in: PostIn) -> PostOut:
    global id, posts
    post = PostOut(**post_in.model_dump(), id=id, created_at=datetime.now(), updated_at=datetime.now())
    posts[id] = post
    id += 1
    return post

@app.put('/posts/{id}')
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

@app.delete('/posts/{id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: Annotated[int, Path(title="The ID of the post")]) -> None:
    global posts
    if id not in posts:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    posts.pop(id)

@app.get('/posts/{id}')
def get_post(id: Annotated[int, Path(title="The ID of the post")]) -> PostOut:
    global posts
    if id not in posts:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    post = posts[id]
    return post