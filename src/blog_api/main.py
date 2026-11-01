from contextlib import asynccontextmanager
from fastapi import FastAPI
from .routers import router
from .database import create_db_and_tables, create_posts

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield

app = FastAPI(lifespan=lifespan)

description = "A lightweight API for managing blog posts, categories, and tags."

tags_metadata = [
    {
        "name": "posts",
        "description": "Operations for managing blog posts.",
    },
]

app = FastAPI(
    title="Blog API",
    description=description,
    version="1.0.0",
    openapi_tags=tags_metadata,
    lifespan=lifespan,
)
app.include_router(router)

@app.get('/health')
def get_health():
    return {"status": "healthy"}