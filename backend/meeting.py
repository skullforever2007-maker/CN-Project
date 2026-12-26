import os
from collections import Counter
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session

from auth import current_user
from database import get_db
from models import Record, Meeting, Vote, Event, Task, User
from network import get_client_ip, in_lab
from records import show

router = APIRouter(prefix="/api/v1/meeting", tags=["meeting"])
VOTE_SECONDS = 90


class VoteIn(BaseModel):
    target_id: int | None = None          # None = skip


def reply(data=None):
    return {"success": True, "data": data, "error": None}


def players(db):                          # in this round; never the Game Master
    rows = db.query(Record).join(User, User.id == Record.user_id).filter(
        User.role != "admin", Record.game_role_encrypted.isnot(None)).order_by(Record.id).all()
    return [(r, show(r)["game_role"]) for r in rows]


def winner(db):
    ps = players(db)
    if not ps:
        return None
    bad = sum(r.is_alive for r, role in ps if role == "impostor")
    good = sum(r.is_alive for r, role in ps if role == "crewmate")
    if bad == 0:
        return "crewmates"
    if bad >= good:
        return "impostors"
    ids = [r.user_id for r, role in ps if role == "crewmate"]
    tasks = db.query(Task).filter(Task.assigned_to.in_(ids)).all()
    return "crewmates" if tasks and all(t.done for t in tasks) else None


def seconds_left(m):
    start = m.created_at
    if start.tzinfo is None:
        start = start.replace(tzinfo=timezone.utc)
    return max(0, VOTE_SECONDS - int((datetime.now(timezone.utc) - start).total_seconds()))


def settle(db):                           # close the meeting when all voted or time is up
    m = db.query(Meeting).filter(Meeting.status == "active").first()
    if not m:
        return
    living = {r.id for r, _ in players(db) if r.is_alive}
    votes = db.query(Vote).filter(Vote.meeting_id == m.id).all()
    if seconds_left(m) and not living <= {v.voter_id for v in votes}:
        return
    top = Counter(v.target_id for v in votes).most_common(2)
    out = None
    if top and top[0][0] is not None and (len(top) == 1 or top[0][1] > top[1][1]):
        out = db.get(Record, top[0][0])
    if out:
        out.is_alive = False
        m.ejected_player_id = out.id
        role = show(out)["game_role"]
        m.outcome_summary = f"{out.nickname} was ejected. They were {'an impostor' if role == 'impostor' else 'a crewmate'}."
    else:
        m.outcome_summary = "Nobody was ejected (skip, tie or no votes)."
    m.status = "closed"
    db.add(Event(kind="meeting", message=m.outcome_summary))
    db.commit()


def living_me(db, user):
    for r, role in players(db):
        if r.user_id == user.id:          # identity comes from the login cookie
            if not r.is_alive:
                raise HTTPException(403, "Ghosts cannot do that")
            if winner(db):
                raise HTTPException(400, "The game is over")
            return r, role
    raise HTTPException(403, "You are not in this round")


def active(db):
    return db.query(Meeting).filter(Meeting.status == "active").first()


def allowed_here(request):
    return os.getenv("ALLOW_ANYWHERE") == "1" or in_lab(get_client_ip(request))


@router.get("/state")
def state(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    settle(db)
    ps = players(db)
    mine = next(((r, role) for r, role in ps if r.user_id == user.id), None)
    last = db.query(Meeting).order_by(Meeting.id.desc()).first()
    m = active(db)
    voted = [v.voter_id for v in db.query(Vote).filter(Vote.meeting_id == m.id)] if m else []
    over = winner(db)
    return reply({
        "me": {"id": mine[0].id, "role": mine[1], "alive": mine[0].is_alive} if mine else None,
        "players": [{"id": r.id, "nickname": r.nickname, "seat": r.lab_seat, "alive": r.is_alive,
                     "role": role if over else None} for r, role in ps],
        "meeting": {"voted": voted, "seconds_left": seconds_left(m)} if m else None,
        "last_result": last.outcome_summary if last else None,
        "winner": over,
        "in_lab": allowed_here(request),
    })


@router.post("/call")
def call(request: Request, user: User = Depends(current_user), db: Session = Depends(get_db)):
    settle(db)
    me, _ = living_me(db, user)
    if not allowed_here(request):
        raise HTTPException(403, "Meetings can only be called from the lab")
    if active(db):
        raise HTTPException(400, "A meeting is already running")
    db.add(Meeting(called_by_id=me.id, status="active"))
    db.add(Event(kind="meeting", message=f"{me.nickname} called an emergency meeting!"))
    db.commit()
    return reply()


@router.post("/vote")
def vote(data: VoteIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    settle(db)
    me, _ = living_me(db, user)
    m = active(db)
    if not m:
        raise HTTPException(400, "No meeting is running")
    if db.query(Vote).filter(Vote.meeting_id == m.id, Vote.voter_id == me.id).first():
        raise HTTPException(400, "You already voted")
    if data.target_id is not None and data.target_id not in [r.id for r, _ in players(db) if r.is_alive]:
        raise HTTPException(400, "Invalid player")
    db.add(Vote(meeting_id=m.id, voter_id=me.id, target_id=data.target_id))
    db.commit()
    settle(db)
    return reply()


@router.post("/kill/{record_id}")
def kill(record_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    settle(db)
    _, role = living_me(db, user)
    if role != "impostor" or active(db):
        raise HTTPException(403, "You cannot kill right now")
    target = next((r for r, x in players(db) if r.id == record_id and x == "crewmate" and r.is_alive), None)
    if not target:
        raise HTTPException(400, "Invalid target")
    target.is_alive = False               # silent: the others must find out
    db.commit()
    return reply()
