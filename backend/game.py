import random
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from admin import admin_only
from auth import current_user
from database import get_db
from models import Record, Task, User, Event, Meeting, Vote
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


@router.post("/admin/assign-roles")            # start a round
def assign_roles(admin: User = Depends(admin_only), db: Session = Depends(get_db)):
    cards = db.query(Record).join(User, User.id == Record.user_id).filter(User.role != "admin").all()
    if len(cards) < 3:
        raise HTTPException(400, "Need at least 3 players")
    impostors = set(c.id for c in random.sample(cards, max(1, len(cards) // 4)))
    for c in cards:
        c.game_role_encrypted = lock("impostor" if c.id in impostors else "crewmate")
        c.is_alive = True
    db.query(Task).delete()
    db.query(Vote).delete()
    db.query(Meeting).delete()
    db.commit()
    add_event(db, "round", "A new round has started. Check your role card!")
    return reply({"players": len(cards), "impostors": len(impostors)})


@router.post("/admin/sabotage")
def sabotage(data: SabotageIn, admin: User = Depends(admin_only),
             db: Session = Depends(get_db)):
    add_event(db, "sabotage", data.message)
    return reply({"message": data.message})