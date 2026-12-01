from fastapi import FastAPI
from controller.auth import auth_router

app = FastAPI()

app.include_router(auth_router)


@app.get("/")
def index():

    return { "status": "ok", "message": "AI Resume Server Running" }

