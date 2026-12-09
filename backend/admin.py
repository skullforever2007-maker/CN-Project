from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from auth import current_user
from database import get_db
from models import User

router = APIRouter(prefix="/api/v1/admin")


def admin_only(user: User = Depends(current_user)):   # manager guard
    if user.role != "admin":
        raise HTTPException(403, "Admins only")
    return user


@router.get("/users")
def list_users(admin: User = Depends(admin_only), db: Session = Depends(get_db)):
    users = [{"id": u.id, "email": u.email, "role": u.role}
             for u in db.query(User).all()]
    return {"success": True, "data": users, "error": None}