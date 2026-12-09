import bcrypt
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import User
from schemas import RegisterIn

router = APIRouter(prefix="/api/v1/auth")


@router.post("/register", status_code=201)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    email = data.email.lower()

    if db.query(User).filter(User.email == email).first():
        raise HTTPException(400, "Email already registered")

    # scramble the password; the real one is never saved
    hashed = bcrypt.hashpw(data.password.encode(), bcrypt.gensalt()).decode()

    user = User(email=email, password_hash=hashed, role="user")
    db.add(user)
    db.commit()

    return {"success": True,
            "data": {"id": user.id, "email": user.email, "role": user.role},
            "error": None}

from datetime import datetime, timedelta, timezone
import jwt
from fastapi import Request, Response
from config import JWT_SECRET, COOKIE_SECURE
from schemas import LoginIn


@router.post("/login")
def login(data: LoginIn, response: Response, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email.lower()).first()

    # compare the typed password with the saved hash
    if not user or len(data.password.encode()) > 72 or not bcrypt.checkpw(
            data.password.encode(), user.password_hash.encode()):
        raise HTTPException(401, "Wrong email or password")

    # make the wristband: who you are + when it expires
    token = jwt.encode(
        {"sub": str(user.id), "role": user.role,
         "exp": datetime.now(timezone.utc) + timedelta(minutes=20)},
        JWT_SECRET, algorithm="HS256")

    response.set_cookie("token", token, httponly=True,
                        secure=COOKIE_SECURE, samesite="strict", max_age=1200)
    return {"success": True, "data": {"email": user.email}, "error": None}


# the guard: checks the wristband
def current_user(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("token")
    if not token:
        raise HTTPException(401, "Not logged in")
    try:
        claims = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid or expired token")
    user = db.get(User, int(claims["sub"]))
    if not user:
        raise HTTPException(401, "User not found")
    return user


@router.get("/me")
def me(user: User = Depends(current_user)):
    return {"success": True,
            "data": {"email": user.email, "role": user.role},
            "error": None}

from schemas import PasswordIn


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie("token")          # take off the wristband
    return {"success": True, "data": None, "error": None}


@router.put("/password")
def change_password(data: PasswordIn, user: User = Depends(current_user),
                    db: Session = Depends(get_db)):
    old = data.old_password.encode()
    if len(old) > 72 or not bcrypt.checkpw(old, user.password_hash.encode()):
        raise HTTPException(400, "Old password is wrong")
    user.password_hash = bcrypt.hashpw(
        data.new_password.encode(), bcrypt.gensalt()).decode()
    db.commit()
    return {"success": True, "data": None, "error": None}