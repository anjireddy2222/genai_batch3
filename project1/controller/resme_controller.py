from fastapi import APIRouter
from models.resume_chat import ResumeChatRequest
from models.resume_chat import ResumeChatResponse
from services.resume import ResumeService

resume_router  = APIRouter(prefix="/api/resume")


# class ApiData():
#     email: str

resume_service = ResumeService()


@resume_router.post("/chat")
def resume_chat(req : ResumeChatRequest):
    # print( req )
    # links = req.links
    # links.append("https://linkedin")
    service_response = resume_service.ai_chat(req)
    
    return service_response
    # return ResumeChatResponse( user_id=req.user_id, resume_id=req.resume_id, name=req.name, email=req.email, links=links, ai_reply="tell me about your work experience.", status=True, message="ok", mobile=req.mobile )


