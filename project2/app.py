from fastapi import FastAPI
from controllers.file_controller import file_router
from controllers.chat_controller import chat_router


app = FastAPI()

app.include_router(file_router)
app.include_router(chat_router)


@app.get("/")
def index():

    return { "message": "RAG server running", "status": "success" }


