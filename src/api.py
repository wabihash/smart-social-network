
from fastapi import FastAPI

app = FastAPI(
    title="Smart Social Network API",
    description="Backend API for the Smart Social Network project.",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Smart Social Network API is running!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
