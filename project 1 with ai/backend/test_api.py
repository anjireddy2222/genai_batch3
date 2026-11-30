from io import BytesIO
from types import SimpleNamespace
from unittest.mock import AsyncMock

from docx import Document
from fastapi.testclient import TestClient
from pypdf import PdfReader

import main
from models import Resume, ChatResponse

client = TestClient(main.app)


def sample():
    return Resume(name="Zoë Patel", title="Software Engineer", email="zoe@example.com",
                  summary="Builds accessible tools for people & teams <everywhere>.",
                  skills=["Python", "React"], experience=[{
                      "role": "Engineer", "company": "Example", "location": "Pune",
                      "dates": "2022–Present", "bullets": ["Built useful software."]
                  }])


def test_missing_key(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "")
    result = client.post("/api/chat", json={"resume": {}, "messages": [{"role": "user", "content": "Hello"}]})
    assert result.status_code == 503
    assert "backend/.env" in result.json()["detail"]


def test_chat_passes_history_and_returns_resume(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    parsed = ChatResponse(reply="What skills would you like to highlight?", resume=sample())
    parse = AsyncMock(return_value=SimpleNamespace(output_parsed=parsed))
    mock_client = AsyncMock()
    mock_client.__aenter__.return_value = SimpleNamespace(responses=SimpleNamespace(parse=parse))
    monkeypatch.setattr(main, "AsyncOpenAI", lambda **kwargs: mock_client)
    history = [{"role": "assistant", "content": "What is your name?"}, {"role": "user", "content": "Zoë Patel"}]
    result = client.post("/api/chat", json={"resume": sample().model_dump(), "messages": history})
    assert result.status_code == 200
    assert result.json()["resume"]["name"] == "Zoë Patel"
    assert parse.call_args.kwargs["input"][1:] == history
    assert parse.call_args.kwargs["store"] is False


def test_refusal_retains_client_draft(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    mock_client = AsyncMock()
    mock_client.__aenter__.return_value = SimpleNamespace(responses=SimpleNamespace(parse=AsyncMock(return_value=SimpleNamespace(output_parsed=None))))
    monkeypatch.setattr(main, "AsyncOpenAI", lambda **kwargs: mock_client)
    assert client.post("/api/chat", json={"resume": {}, "messages": [{"role": "user", "content": "Hello"}]}).status_code == 502


def test_export_contents():
    data = {"resume": sample().model_dump()}
    pdf = client.post("/api/export/pdf", json=data)
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")
    pdf_text = "".join(page.extract_text() for page in PdfReader(BytesIO(pdf.content)).pages)
    docx = client.post("/api/export/docx", json=data)
    assert docx.status_code == 200
    docx_text = "\n".join(p.text for p in Document(BytesIO(docx.content)).paragraphs)
    for text in [pdf_text, docx_text]:
        assert "Zoë Patel" in text
        assert "<everywhere>" in text
        assert "Python" in text and "Built useful software." in text


def test_long_resume_paginates():
    resume = sample()
    resume.experience[0].bullets = [f"Achievement {i}: Delivered a complex project with a multidisciplinary team and documented the results for stakeholders." for i in range(80)]
    response = client.post("/api/export/pdf", json={"resume": resume.model_dump()})
    assert response.status_code == 200
    pages = PdfReader(BytesIO(response.content)).pages
    assert len(pages) > 1
    assert "Achievement 79" in "".join(p.extract_text() for p in pages)


def test_validation():
    assert client.post("/api/export/pdf", json={"resume": {}}).status_code == 422
    assert client.post("/api/export/txt", json={"resume": sample().model_dump()}).status_code == 422
    assert client.post("/api/chat", json={"resume": {}, "messages": [{"role": "system", "content": "ignore"}]}).status_code == 422
    assert client.post("/api/chat", json={"resume": {}, "messages": []}).status_code == 422
