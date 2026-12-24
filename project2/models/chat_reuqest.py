from pydantic import BaseModel


class ChatRequest(BaseModel):
    user_id: int
    conv_id: int
    user_msg: str




