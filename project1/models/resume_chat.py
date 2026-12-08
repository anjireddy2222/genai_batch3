from pydantic import BaseModel


class ResumeChatRequest(BaseModel):
    user_id: int
    resume_id: int
    name: str
    email: str
    mobile: str
    links: list
    user_message: str


"""
contact details -> mobile, email
name
links -> github, linkedin, project links
technologies
exp
projects
"""


class ResumeChatResponse(BaseModel):
    user_id: int
    resume_id: int
    name: str
    email: str
    mobile: str
    links: list
    ai_reply: str
    status: bool
    message: str






# ai: name?
# user: anji 

