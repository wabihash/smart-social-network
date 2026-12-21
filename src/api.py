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
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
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


@app.post("/users/{user_id}/friends/{friend_id}")
def add_user_friend(
    user_id: int = Path(gt=0),
    friend_id: int = Path(gt=0),
):
    try:
        if database.get_user(user_id) is None:
            raise HTTPException(status_code=404, detail="User not found")
        if database.get_user(friend_id) is None:
            raise HTTPException(status_code=404, detail="Friend not found")
        created = database.add_friendship(user_id, friend_id)
        return {"user_id": user_id, "friend_id": friend_id, "created": created}
    except HTTPException:
        raise
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.delete("/users/{user_id}/friends/{friend_id}")
def remove_user_friend(
    user_id: int = Path(gt=0),
    friend_id: int = Path(gt=0),
):
    try:
        if database.get_user(user_id) is None:
            raise HTTPException(status_code=404, detail="User not found")
        if database.get_user(friend_id) is None:
            raise HTTPException(status_code=404, detail="Friend not found")
        removed = database.remove_friendship(user_id, friend_id)
        return {"user_id": user_id, "friend_id": friend_id, "removed": removed}
    except HTTPException:
        raise
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
# --- Screen 16: cleaning report -------------------------------------------

def _report_json(report):
    return {
        "loaded": report["loaded"],
        "skipped": [
            {"row_id": row_id, "reason": reason}
            for row_id, reason in report["skipped"]
        ],
    }


@app.get("/cleaning-report")
def cleaning_report():
    try:
        _, _, user_report, friendship_report = load_network(dirty=True)

        return {
            "users": _report_json(user_report),
            "friendships": _report_json(friendship_report),
        }
    except (ValueError, RuntimeError) as error:
        raise HTTPException(status_code=500, detail=str(error))


# Why a user is suggested: connection path + shared friends
@app.get("/why-suggested")
def get_why_suggested(
    user_id: int = Query(gt=0),
    candidate_id: int = Query(gt=0)
):
    try:
        user = database.get_user(user_id)
        candidate = database.get_user(candidate_id)
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")
        if candidate is None:
            raise HTTPException(status_code=404, detail="Candidate not found")

        shared = database.get_mutual_friends(user_id, candidate_id) or []

        path = [user_id]
        path_names = [user["name"]]
        if shared:
            first = shared[0]
            path.append(first["id"])
            path_names.append(first["name"])
        path.append(candidate_id)
        path_names.append(candidate["name"])

        return {
            "user_id": user_id,
            "candidate_id": candidate_id,
            "path": path,
            "path_names": path_names,
            "shared_friends": shared,
        }
    except HTTPException:
        raise
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


# Dismissed suggestions for a user
@app.get("/dismissed")
def get_dismissed(user_id: int = Query(gt=0)):
    try:
        user = database.get_user(user_id)
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")

        dismissed_ids = database.list_dismissed(user_id)
        dismissed = []
        for did in dismissed_ids:
            person = database.get_user(did)
            if person is not None:
                dismissed.append({"id": did, "name": person["name"]})

        return {"dismissed": dismissed}
    except HTTPException:
        raise
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
# Update a user's profile (name)
@app.put("/users/{user_id}")
def update_user_profile(
    user_id: int = Path(gt=0),
    name: str = Query(min_length=1, max_length=200)
):
    try:
        existing = database.get_user(user_id)
        if existing is None:
            raise HTTPException(status_code=404, detail="User not found")

        changed = database.update_user(user_id, name)
        if not changed:
            raise HTTPException(status_code=404, detail="User not found")

        return database.get_user(user_id)
    except HTTPException:
        raise
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
# Two-hop network for the My network screen (screen 12)
@app.get("/users/{user_id}/network")
def get_user_network(user_id: int = Path(gt=0)):
    try:
        user = database.get_user(user_id)
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")

        users, edges = database.load_two_hop_network(user_id)

        # Convert {id: name} dict to list of {id, name}
        nodes = [{"id": uid, "name": name} for uid, name in users.items()]
        # Convert edge tuples to {a, b}
        edge_list = [{"a": a, "b": b} for a, b in edges]

        return {
            "user_id": user_id,
            "nodes": nodes,
            "edges": edge_list,
        }
    except HTTPException:
        raise
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
# Cleaning report for screen 16: the dirty tables and what the loader skipped
