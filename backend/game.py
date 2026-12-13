import random
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from admin import admin_only
from auth import current_user
from database import get_db
from models import Record, Task, User, Event
from network import get_client_ip, in_lab
from records import lock

router = APIRouter(prefix="/api/v1")


def reply(data=None):
    return {"success": True, "data": data, "error": None}


def add_event(db, kind, message):
    db.add(Event(kind=kind, message=message))
    db.commit()


class TaskIn(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    user_id: int


class SabotageIn(BaseModel):
    message: str = Field(min_length=1, max_length=100)


# ---------- player routes ----------

@router.get("/tasks")                          # my tasks only
def my_tasks(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.query(Task).filter(Task.assigned_to == user.id).order_by(Task.id).all()
    return reply([{"id": t.id, "title": t.title, "done": t.done} for t in rows])


@router.post("/tasks/{task_id}/done")
def finish_task(task_id: int, user: User = Depends(current_user),
                db: Session = Depends(get_db)):
    t = db.get(Task, task_id)
    if not t or t.assigned_to != user.id:      # not yours = same as not found
        raise HTTPException(404, "No task found")
    t.done = True
    db.commit()
    return reply({"id": t.id, "title": t.title, "done": t.done})


@router.post("/meeting")                       # lab gate
def meeting(request: Request, user: User = Depends(current_user),
            db: Session = Depends(get_db)):
    if not in_lab(get_client_ip(request)):
        raise HTTPException(403, "Emergency meetings are only allowed in the lab")
    card = db.query(Record).filter(Record.user_id == user.id).first()
    if card and not card.is_alive:
        raise HTTPException(403, "Eliminated players cannot call a meeting")
    who = card.nickname if card else user.email
    add_event(db, "meeting", f"Emergency meeting called by {who}")
    return reply({"message": f"Emergency meeting called by {who}"})


@router.get("/events")                         # latest news for the player screen
def events(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.query(Event).order_by(Event.id.desc()).limit(10).all()
    return reply([{"id": e.id, "kind": e.kind, "message": e.message,
                   "created_at": e.created_at.isoformat()} for e in rows])


# ---------- Game Master routes ----------

@router.post("/admin/tasks", status_code=201)
def create_task(data: TaskIn, admin: User = Depends(admin_only),
                db: Session = Depends(get_db)):
    if not db.get(User, data.user_id):
        raise HTTPException(404, "No such user")
    t = Task(title=data.title, assigned_to=data.user_id)
    db.add(t)
    db.commit()
    return reply({"id": t.id, "title": t.title, "assigned_to": t.assigned_to})


@router.post("/admin/eliminate/{record_id}")
def eliminate(record_id: int, admin: User = Depends(admin_only),
              db: Session = Depends(get_db)):
    r = db.get(Record, record_id)
    if not r:
        raise HTTPException(404, "No card found")
    r.is_alive = False
    db.commit()
    add_event(db, "eliminated", f"{r.nickname} was eliminated")
    return reply({"id": r.id, "nickname": r.nickname, "is_alive": r.is_alive})


@router.post("/admin/assign-roles")            # start a round
def assign_roles(admin: User = Depends(admin_only), db: Session = Depends(get_db)):
    cards = db.query(Record).all()
    if len(cards) < 2:
        raise HTTPException(400, "Need at least 2 players")
    impostors = set(c.id for c in random.sample(cards, max(1, len(cards) // 4)))
    for c in cards:
        c.game_role_encrypted = lock("impostor" if c.id in impostors else "crewmate")
        c.is_alive = True
    db.commit()
    add_event(db, "round", "A new round has started. Check your role card!")
    return reply({"players": len(cards), "impostors": len(impostors)})


@router.post("/admin/sabotage")
def sabotage(data: SabotageIn, admin: User = Depends(admin_only),
             db: Session = Depends(get_db)):
    add_event(db, "sabotage", data.message)
    return reply({"message": data.message})