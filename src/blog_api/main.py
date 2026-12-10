from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Literal

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel

from .database import create_db_and_tables
from .routers import router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    create_db_and_tables()
    yield


description = "A lightweight API for managing blog posts."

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


class Health(BaseModel):
    status: Literal["healthy"]


@app.get("/health")
def get_health() -> Health:
    return Health(status="healthy")


if __name__ == "__main__":  # Run Uvicorn directly for local debugging
    uvicorn.run(app, host="127.0.0.1", port=8000)
