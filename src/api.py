from fastapi import FastAPI, HTTPException, Query, Path
from fastapi.middleware.cors import CORSMiddleware
from src import database
from src.loader import load_network

app = FastAPI(
    title="Smart Social Network API",
    description="Backend API for the Smart Social Network project.",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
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


# Search users by name prefix
# Keep this route before /users/{user_id}.
@app.get("/users/search")
def search_users(
    prefix: str = Query(min_length=1),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):
    try:
        items = database.search_users_by_prefix(prefix, limit, offset)
        total = database.count_users_by_prefix(prefix)

        return {
            "items": items,
            "limit": limit,
            "offset": offset,
            "total": total
        }
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


# List all users
@app.get("/users")
def get_users(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):
    try:
        items = database.list_users(limit, offset)
        total = database.count_users()

        return {
            "items": items,
            "limit": limit,
            "offset": offset,
            "total": total
        }
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


# Get one user's profile
@app.get("/users/{user_id}")
def get_user(
    user_id: int = Path(gt=0)
):
    try:
        user = database.get_user(user_id)

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        return user
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


# List a user's friends
@app.get("/users/{user_id}/friends")
def get_user_friends(
    user_id: int = Path(gt=0),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):
    try:
        user = database.get_user(user_id)

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        items = database.list_friends(user_id, limit, offset)
        total = database.count_friends(user_id)

        return {
            "items": items,
            "limit": limit,
            "offset": offset,
            "total": total
        }
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
# --- Screen 16: cleaning report -------------------------------------------

def _report_json(report):
    return {
        "loaded": report["loaded"],
        "skipped": [
            {"line": line, "reason": reason}
            for line, reason in report["skipped"]
        ],
    }


@app.get("/cleaning-report")
def cleaning_report():
    try:
   _, _, user_report, frienship_report = load_network(dirty=True)
     return {
            "users": _report_json(user_report),
            "friendships": _report_json(friendship_report),
        }
    except (ValueError, RuntimeError) as error:
        raise HTTPException(status_code=500, detail=str(error))