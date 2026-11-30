from typing import Literal
from pydantic import BaseModel, Field, model_validator


class Experience(BaseModel):
    role: str
    company: str
    location: str
    dates: str
    bullets: list[str]


class Education(BaseModel):
    degree: str
    institution: str
    dates: str
    details: str


class Project(BaseModel):
    name: str
    link: str
    bullets: list[str]


class Resume(BaseModel):
    name: str = ""
    title: str = ""
    email: str = ""
    phone: str = ""
    location: str = ""
    links: list[str] = Field(default_factory=list)
    summary: str = ""
    experience: list[Experience] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    projects: list[Project] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=12000)


class ChatRequest(BaseModel):
    resume: Resume
    messages: list[Message] = Field(min_length=1, max_length=500)

    @model_validator(mode="after")
    def validate_conversation(self):
        if self.messages[-1].role != "user":
            raise ValueError("The final message must be from the user")
        if len(self.model_dump_json()) > 200000:
            raise ValueError("Conversation is too large")
        return self


class ChatResponse(BaseModel):
    reply: str
    resume: Resume


class ExportRequest(BaseModel):
    resume: Resume

    @model_validator(mode="after")
    def validate_resume(self):
        if not self.resume.name.strip():
            raise ValueError("Add your name before downloading")
        if len(self.resume.model_dump_json()) > 100000:
            raise ValueError("Resume is too large")
        return self
