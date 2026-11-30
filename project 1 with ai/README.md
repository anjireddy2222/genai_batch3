# Folio — AI Resume Builder

A React (JavaScript) + FastAPI application. Opens directly into a conversational resume builder: chat on the left, live resume preview on the right. No sign-in or resume forms. On small screens, switch between Conversation and Resume preview.

## Run locally

Requirements: Node.js 20.19+ and Python 3.10+.

In a terminal, from this directory:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env # Only if .env does not already exist
```

Set `OPENAI_API_KEY` in `backend/.env`. Optionally change `OPENAI_MODEL` (defaults to `gpt-4.1-mini`, requires Responses API structured output support). The API key is never sent to the frontend. Restart the backend after changing `.env`.

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

In another terminal, from this directory:

```powershell
cd frontend
npm install
npm run dev
```

Open http://127.0.0.1:5173. API documentation: http://127.0.0.1:8000/docs.

For macOS/Linux, use `.venv/bin/python` instead of `.\.venv\Scripts\python.exe` and `cp .env.example .env`.

## Behavior

- The assistant asks focused follow-up questions using the full chat history and current resume. Paste an existing resume or describe your background in plain language. Ask for corrections or skip any question.
- OpenAI returns a validated reply and complete resume via the [Responses API with structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs). Unknown facts remain empty; the prompt forbids invented claims.
- Resume and chat save to browser localStorage under `folio.resume.v1`. Refresh to resume. This storage is specific to your browser and origin, unencrypted, and cleared by the Start fresh action. Storage failures are displayed in the header.
- Chat sends the current resume and conversation to FastAPI and OpenAI with `store=False`. This flag does not override OpenAI's provider data-retention policies. The backend does not persist resumes or chat in a database or files.
- Download buttons become available once a name exists. Review the preview and request edits before downloading. DOCX is editable; PDF is searchable and paginated. Both exports include the same content as the preview, with native document layouts; exact screen wrapping may differ.
- Exports do not need an OpenAI key. Unicode PDF fonts use Arial on Windows or DejaVu Sans on Linux. Set `PDF_FONT_PATH` and `PDF_BOLD_FONT_PATH` in `.env` to TTF files supporting your language if needed. Without a supported font, PDF falls back to Helvetica with limited character support.
- Failed chats preserve the pending message and offer Retry or Edit. Downloads and chat errors are shown without deleting the draft.

## API

| Endpoint | Purpose |
| --- | --- |
| `GET /api/health` | Backend status and whether an API key is configured |
| `POST /api/chat` | `{ "resume": {...}, "messages": [{ "role": "user", "content": "..." }] }` → `{ "reply": "...", "resume": {...} }` |
| `POST /api/export/pdf` | `{ "resume": {...} }` → PDF download |
| `POST /api/export/docx` | `{ "resume": {...} }` → Word download |

See `backend/models.py` or `/docs` for the resume schema. Conversations are limited to 500 messages / 200 KB, individual messages to 12,000 characters, and exports to 100 KB of resume data.

## Checks

```powershell
cd frontend
npm run build
cd ../backend
.\.venv\Scripts\python.exe -m pytest -q
```

The tests cover mocked AI integration, history forwarding, refusal handling, missing keys, request validation, document contents, and multipage PDF generation. Real AI calls require your own configured key and quota.

The Vite development server proxies `/api` to port 8000. For deployment, serve `frontend/dist` and proxy `/api` to FastAPI on the same origin; update `ALLOWED_ORIGINS` if hosting separately. This intentionally has no authentication. Add infrastructure-level rate limiting and spending controls before exposing the billable chat endpoint publicly. Google Fonts is optional; system fonts are used if unavailable.
