from contextlib import asynccontextmanager
from fastapi import FastAPI
from .routers import router
from .database import create_db_and_tables, create_posts

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    create_posts()
    yield

app = FastAPI(lifespan=lifespan)

app.include_router(router)

@app.get('/health')
def get_health():
    return {"status": "healthy"}