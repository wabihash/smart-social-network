from fastapi import FastAPI, HTTPException, Query, Path, Response
from pydantic import BaseModel
import base64
import re
from src.password_utils import hash_password, verify_password
from fastapi.middleware.cors import CORSMiddleware
from src import database
from src.loader import load_network
from src.main import load_database_structures, recommend
from src.queue import Queue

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

class SignupBody(BaseModel):
    name: str
    email: str
    password: str

class LoginBody(BaseModel):
    email: str
    password: str

class ProfileBody(BaseModel):
    name: str
    bio: str | None = None
    email: str | None = None

class PhotoBody(BaseModel):
    photo: str

class DismissBody(BaseModel):
    user_id: int
    dismissed_id: int

class FriendRequestBody(BaseModel):
    from_id: int
    to_id: int

class AnswerBody(BaseModel):
    status: str

def _person(uid, users, photos):
    return {"id": uid, "name": users[uid], "has_photo": uid in photos}

@app.get("/users/{user_id}/suggestions")
def suggestions(user_id: int, limit: int = Query(default=10, ge=1, le=50)):
    users, graph, _ = load_database_structures()
    if user_id not in users: raise HTTPException(404, "User not found")
    dismissed=set(database.list_dismissed(user_id)); requested=database.pending_request_targets(user_id); photos=database.users_with_photo()
    items=[]
    for cid,name,count,shared in recommend(graph,user_id,len(users)):
        if cid in dismissed: continue
        item=_person(cid,users,photos); item.update(mutual=count, shared=[_person(s,users,photos) | {"has_photo": False} for s in shared], requested=cid in requested); items.append(item)
        if len(items)>=limit: break
    return {"items":items}

@app.post("/dismissed",status_code=201)
def dismiss(body: DismissBody):
    if body.user_id==body.dismissed_id: raise HTTPException(400,"Cannot dismiss yourself")
    if database.get_user(body.user_id) is None or database.get_user(body.dismissed_id) is None: raise HTTPException(404,"User not found")
    if not database.dismiss_user(body.user_id,body.dismissed_id): raise HTTPException(409,"Already dismissed")
    return {"user_id":body.user_id,"dismissed_id":body.dismissed_id}

@app.delete("/dismissed/{user_id}/{dismissed_id}",status_code=204)
def undo_dismiss_route(user_id:int,dismissed_id:int):
    if not database.undo_dismiss(user_id,dismissed_id): raise HTTPException(404,"Dismissal not found")
    return Response(status_code=204)

@app.post("/friend-requests",status_code=201)
def send_friend_request(body: FriendRequestBody):
    if body.from_id==body.to_id: raise HTTPException(400,"Cannot request yourself")
    if database.get_user(body.from_id) is None or database.get_user(body.to_id) is None: raise HTTPException(404,"User not found")
    if database.are_friends(body.from_id,body.to_id): raise HTTPException(409,"Already friends")
    try: rid=database.create_friend_request(body.from_id,body.to_id)
    except Exception as exc:
        if database._sqlstate(exc)=="23505": raise HTTPException(409,"A request is already pending")
        raise
    return {"id":rid,"status":"pending"}

@app.get("/users/{user_id}/friend-requests")
def user_friend_requests(user_id:int):
    users,graph,_=load_database_structures()
    if user_id not in users: raise HTTPException(404,"User not found")
    received,sent=database.list_friend_requests(user_id); photos=database.users_with_photo()
    rq=Queue(); sq=Queue()
    for row in received: rq.enqueue(row)
    for row in sent: sq.enqueue(row)
    rec=[]; out=[]
    while not rq.is_empty():
        rid,uid,name,created=rq.dequeue(); rec.append({"id":rid,"from":_person(uid,users,photos),"mutual":len(set(graph.friends_of(uid)) & set(graph.friends_of(user_id))),"created_at":created})
    while not sq.is_empty():
        rid,uid,status,created=sq.dequeue(); out.append({"id":rid,"to":_person(uid,users,photos),"status":status,"created_at":created})
    return {"received":rec,"sent":out}

def notify_suggestion_changes(graph_before, graph_after, a, b):
    users=graph_after.users(); n=len(users); rows=[]
    people={a,b} | graph_after.friends_of(a) | graph_after.friends_of(b)
    for p in people:
        before={x[0]:x[2] for x in recommend(graph_before,p,n)} if graph_before.has_user(p) else {}
        after={x[0]:x[2] for x in recommend(graph_after,p,n)} if graph_after.has_user(p) else {}
        dismissed=set(database.list_dismissed(p))
        for cid,count in after.items():
            if cid in dismissed: continue
            name=graph_after.name_of(cid)
            if cid not in before: message=f"New suggestion: {name}, {count} mutual friend{'s' if count != 1 else ''}."
            elif count>before[cid]: message=f"You now have {count} mutual friends with {name}."
            else: continue
            rows.append((p,message,cid))
    database.insert_notifications(rows)

def _copy_graph(graph):
    from src.graph import Graph
    copy=Graph()
    for uid in graph.users(): copy.add_user(uid,graph.name_of(uid))
    for uid in graph.users():
        for friend in graph.friends_of(uid):
            if uid < friend: copy.add_friendship(uid,friend)
    return copy

@app.put("/friend-requests/{request_id}")
def answer_request(request_id:int, body:AnswerBody):
    if body.status not in {"accepted","declined"}: raise HTTPException(400,"Invalid status")
    users,graph,_=load_database_structures()
    try: result=database.answer_friend_request(request_id,body.status)
    except ValueError as exc: raise HTTPException(400,str(exc))
    if result is None: raise HTTPException(404,"Request not found")
    if result.get("conflict"): raise HTTPException(409,"Request is not pending")
    if body.status=="accepted":
        after=_copy_graph(graph); after.add_friendship(result['sender'],result['receiver'])
        notify_suggestion_changes(graph,after,result['sender'],result['receiver'])
    return {"id":request_id,"status":body.status}

@app.get("/users/{user_id}/notifications")
def notifications(user_id:int):
    if database.get_user(user_id) is None: raise HTTPException(404,"User not found")
    rows=database.list_notifications(user_id); items=[]
    for rid,msg,read,created,actor,name,photo in rows:
        items.append({"id":rid,"message":msg,"read":read,"created_at":created,"actor":({"id":actor,"name":name,"has_photo":photo} if actor is not None else None)})
    return {"items":items,"unread":sum(not x['read'] for x in items)}

@app.put("/users/{user_id}/notifications/read-all")
def read_all(user_id:int):
    if database.get_user(user_id) is None: raise HTTPException(404,"User not found")
    return {"updated":database.mark_notifications_read(user_id)}

_DUMMY_HASH = hash_password("fixed-dummy-password")

@app.post("/auth/signup", status_code=201)
def signup(body: SignupBody):
    name, email = body.name.strip(), body.email.strip()
    if not name or len(name) > 200: raise HTTPException(400, "Name must be nonblank and at most 200 characters")
    if len(email) > 254 or "@" not in email or not all(email.split("@", 1)): raise HTTPException(400, "Enter a valid email address")
    if not 8 <= len(body.password) <= 128: raise HTTPException(400, "Password must be between 8 and 128 characters")
    try: return database.create_account(name, email, hash_password(body.password))
    except database.EmailTakenError: raise HTTPException(409, "That email already has an account")

@app.post("/auth/login")
def login(body: LoginBody):
    row = database.get_login_row(body.email)
    valid = verify_password(body.password, row["password_hash"] if row and row["password_hash"] else _DUMMY_HASH)
    if not row or not row["password_hash"] or not valid: raise HTTPException(401, "Wrong email or password")
    return {k: row[k] for k in ("id", "name", "email", "bio", "has_photo")}

@app.put("/users/{user_id}/photo")
def upload_photo(user_id: int, body: PhotoBody):
    match = re.fullmatch(r"data:(image/(?:jpeg|png));base64,(.*)", body.photo, re.DOTALL)
    try: data = base64.b64decode(match.group(2), validate=True) if match else b""
    except Exception: data = b""
    kind = match.group(1) if match else ""
    signature = b"\xff\xd8\xff" if kind == "image/jpeg" else b"\x89PNG\r\n\x1a\n"
    if not match or len(data) > 300000 or not data.startswith(signature): raise HTTPException(400, "Invalid image data")
    if not database.set_photo(user_id, data, kind): raise HTTPException(404, "User not found")
    return {"id": user_id, "has_photo": True}

@app.delete("/users/{user_id}/photo", status_code=204)
def delete_photo(user_id: int):
    if not database.clear_photo(user_id): raise HTTPException(404, "User not found")
    return Response(status_code=204)

@app.get("/users/{user_id}/photo")
def download_photo(user_id: int):
    photo = database.get_photo(user_id)
    if not photo: raise HTTPException(404, "Photo not found")
    return Response(photo[0], media_type=photo[1], headers={"Cache-Control": "no-cache"})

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
        users, graph, _ = load_database_structures(); photos=database.users_with_photo()
        for item in items:
            friend=item['id']; item['has_photo']=friend in photos
            item['mutual']=len(graph.friends_of(user_id) & graph.friends_of(friend))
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
        if database.are_friends(user_id,friend_id): raise HTTPException(409,"Already friends")
        users, before, _=load_database_structures()
        created = database.add_friendship(user_id, friend_id)
        database.accept_pending_pair(user_id, friend_id)
        after=_copy_graph(before); after.add_friendship(user_id,friend_id)
        notify_suggestion_changes(before,after,user_id,friend_id)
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
        users, graph, _ = load_database_structures()
        photos = database.users_with_photo()
        dismissed = []
        for did in dismissed_ids:
            person = database.get_user(did)
            if person is not None:
                dismissed.append({"id": did, "name": person["name"], "has_photo": did in photos,
                                  "mutual": len(graph.friends_of(user_id) & graph.friends_of(did))})

        return {"dismissed": dismissed}
    except HTTPException:
        raise
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
@app.put("/users/{user_id}")
def update_user_profile(user_id: int = Path(gt=0), body: ProfileBody = ...):
    try:
        if body.email is not None and (len(body.email.strip()) > 254 or "@" not in body.email or not all(body.email.strip().split("@", 1))):
            raise HTTPException(400, "Enter a valid email address")
        if not database.update_profile(user_id, body.name, body.bio, body.email, "bio" in body.model_fields_set):
            raise HTTPException(status_code=404, detail="User not found")
        return database.get_user(user_id)
    except database.EmailTakenError:
        raise HTTPException(409, "That email already has an account")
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
