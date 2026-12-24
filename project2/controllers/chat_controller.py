from fastapi import APIRouter
from models.chat_reuqest import ChatRequest
from services.chat_service import ChatService
chat_router = APIRouter( prefix="/api/chat")

chat_service = ChatService()

@chat_router.post("/")
def chat( req : ChatRequest ):

    response = chat_service.chat(req)

    return { "messgae": "ok", "sttaus": "success", "data": response }

