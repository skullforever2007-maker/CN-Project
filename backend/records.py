from cryptography.fernet import Fernet
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from admin import admin_only
from auth import current_user
from config import FERNET_KEY
from database import get_db
from models import Record, User
from schemas import RecordIn

router = APIRouter(prefix="/api/v1/records")
locker = Fernet(FERNET_KEY.encode())          # the lock and key

def reply(data=None):
    return {"success": True, "data": data, "error": None}

def show(r):                                  # unlock phone for the reply
    role = (locker.decrypt(r.game_role_encrypted.encode()).decode()
            if r.game_role_encrypted else None)
    return {"id": r.id, "nickname": r.nickname,
            "phone": locker.decrypt(r.phone_encrypted.encode()).decode(),
            "lab_seat": r.lab_seat,
            "is_alive": r.is_alive,
            "game_role": role}

def lock(phone):
    return locker.encrypt(phone.encode()).decode()

@router.post("", status_code=201)             # create my card
def create(data: RecordIn, user: User = Depends(current_user),
           db: Session = Depends(get_db)):
    if db.query(Record).filter(Record.user_id == user.id).first():
        raise HTTPException(400, "You already have a card")
    r = Record(user_id=user.id, nickname=data.nickname,
               phone_encrypted=lock(data.phone),
               lab_seat=data.lab_seat)
    db.add(r)
    db.commit()
    return reply(show(r))

@router.get("")                               # read cards
def read(user: User = Depends(current_user), db: Session = Depends(get_db)):
    query = db.query(Record)
    if user.role != "admin":                  # users see only their own
        query = query.filter(Record.user_id == user.id)
    return reply([show(r) for r in query.all()])

@router.put("/me")                            # change my card
def update(data: RecordIn, user: User = Depends(current_user),
           db: Session = Depends(get_db)):
    r = db.query(Record).filter(Record.user_id == user.id).first()
    if not r:
        raise HTTPException(404, "No card found")
    r.nickname = data.nickname
    r.phone_encrypted = lock(data.phone)
    r.lab_seat = data.lab_seat
    db.commit()
    return reply(show(r))

@router.delete("/{record_id}")                # admin removes a card
def delete(record_id: int, admin: User = Depends(admin_only),
           db: Session = Depends(get_db)):
    r = db.get(Record, record_id)
    if not r:
        raise HTTPException(404, "No card found")
    db.delete(r)
    db.commit()
    return reply()
