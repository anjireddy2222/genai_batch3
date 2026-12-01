from fastapi import APIRouter

auth_router = APIRouter(prefix="/api/auth")


@auth_router.post("/login")
def login():
    return { "status": "ok", "message": "login success" }


@auth_router.post("/signup")
def signup():
    return { "status": "ok", "message": "Signup success" }


