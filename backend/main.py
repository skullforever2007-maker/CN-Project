import socket
from fastapi import FastAPI, Depends
from fastapi.exceptions import RequestValidationError
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from config import SERVER_IP
from database import engine, Base, get_db
import models
import whoami

Base.metadata.create_all(bind=engine)   # creates the tables if missing

app = FastAPI()

# one consistent response format for everything
def ok(data=None):
    return {"success": True, "data": data, "error": None}

# FastAPI uses 422 for bad input; the project wants 400
@app.exception_handler(RequestValidationError)
async def validation_handler(request, exc):
    return JSONResponse(status_code=400, content={
        "success": False, "data": None,
        "error": jsonable_encoder(exc.errors())})

# make 401/403/404 errors use the same format
@app.exception_handler(StarletteHTTPException)
async def http_handler(request, exc):
    return JSONResponse(status_code=exc.status_code, content={
        "success": False, "data": None, "error": exc.detail})

@app.get("/api/v1/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False
    return ok({"hostname": socket.gethostname(),
               "ip": SERVER_IP,
               "database": db_ok})
app.include_router(whoami.router)


from auth import router as auth_router
app.include_router(auth_router)


from admin import router as admin_router
app.include_router(admin_router)

from records import router as records_router
app.include_router(records_router)

from game import router as game_router
app.include_router(game_router)

import meeting
app.include_router(meeting.router)