from fastapi import FastAPI
from blog_api.routers import posts

app = FastAPI()

app.include_router(posts.router)

@app.get('/health')
def get_health():
    return {"status": "healthy"}