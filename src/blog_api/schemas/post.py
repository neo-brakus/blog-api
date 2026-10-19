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