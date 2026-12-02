from fastapi import FastAPI
from controller.auth import auth_router
from config.llm_client import LlmClient
app = FastAPI()

app.include_router(auth_router)

llm_client = LlmClient.get_llm_client()

@app.get("/")
def index():
    print(llm_client)
    return { "status": "ok", "message": "AI Resume Server Running" }

