# AI Customer Support Platform

A production-ready customer support chatbot built as a FastAPI REST API, powered by **LangChain ConversationChain** and **Groq (llama3-8b-8192)**, with a **Streamlit** frontend and **SQLite** session storage.

---

## Architecture

```
Streamlit UI  ──►  FastAPI Backend  ──►  LangChain ConversationChain
     │                   │                         │
     │            Logging Middleware          Groq (llama3)
     │            Rate-limit (60/min)
     │                   │
     │            Pydantic v2 Schemas
     │                   │
     └───────────  SQLite (sessions + messages)
```

**Request flow:**
1. User types a message in the Streamlit UI
2. UI calls `POST /api/v1/sessions/{id}/messages`
3. Middleware logs the request and checks rate limit
4. Router fetches conversation history from SQLite
5. `service.py` builds a LangChain `ConversationChain`, seeds it with history, calls Groq API
6. AI reply is saved to SQLite and returned to the UI

---

## Project Structure

```
Cust_Support/
├── app/
│   ├── __init__.py
│   ├── config.py          # pydantic-settings, reads .env
│   ├── database.py        # SQLAlchemy engine + session factory
│   ├── main.py            # FastAPI app, CORS, rate-limit middleware
│   ├── models.py          # ChatSession + Message ORM models
│   ├── schemas.py         # Pydantic v2 request/response schemas
│   ├── service.py         # LangChain ConversationChain + Groq
│   └── routers/
│       ├── __init__.py
│       └── chat.py        # /sessions, /messages, /history endpoints
├── tests/
│   ├── conftest.py        # TestClient, in-memory DB, mock fixtures
│   ├── test_sessions.py
│   ├── test_messages.py
│   ├── test_history.py
│   ├── test_service.py
│   └── test_rate_limit.py
├── streamlit_app.py       # Streamlit UI
├── Dockerfile             # FastAPI backend image
├── Dockerfile.ui          # Streamlit UI image
├── docker-compose.yml     # One-command startup
├── postman_collection.json
├── pytest.ini             # Coverage threshold: 90%
├── req.txt
└── .env                   # GROQ_API_KEY (never commit this)
```

---

## Quick Start

### Option 1 — Docker (recommended)

```bash
# 1. Add your Groq API key to .env
echo "GROQ_API_KEY=your_key_here" > .env

# 2. Start everything
docker compose up --build

# API  →  http://localhost:8000
# UI   →  http://localhost:8501
# Docs →  http://localhost:8000/docs
```

### Option 2 — Local

```bash
pip install -r req.txt

# Terminal 1 – backend
uvicorn app.main:app --reload

# Terminal 2 – frontend
streamlit run streamlit_app.py
```

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET  | `/` | Health check |
| POST | `/api/v1/sessions` | Create a new chat session |
| POST | `/api/v1/sessions/{session_id}/messages` | Send a message, get AI reply |
| GET  | `/api/v1/sessions/{session_id}/history` | Fetch full conversation history |

Full interactive docs at **http://localhost:8000/docs** (Swagger UI) or **/redoc**.

---

## Running Tests

```bash
pytest
# Runs all tests with coverage report
# Fails if coverage drops below 90%
```

---

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GROQ_API_KEY` | ✅ Yes | — | Your Groq API key |
| `DATABASE_URL` | No | `sqlite:///./customer_support.db` | SQLAlchemy DB URL |

---

## Error Handling

| Scenario | HTTP Status |
|----------|-------------|
| Session not found | 404 |
| Empty or too-long message | 422 |
| Rate limit exceeded (>60 req/min) | 429 |
| Internal server error | 500 |
