# Content Review & Approval Operations Center

Multi-agent platform for AI-driven content review and approval.  
Stack: **LangGraph** · **FastAPI** · **WebSockets** · **React + TypeScript + Vite + Tailwind**

---

## Prerequisites

- Python 3.11+
- Node.js 18+
- [uv](https://docs.astral.sh/uv/) (`pip install uv`)

---

## Setup

```bash
# Backend
cd backend
cp .env.example .env   # fill in your API keys
uv sync

# Frontend
cd ../frontend
npm install
```

---

## Run locally

### Start the API server

```bash
cd backend
uv run uvicorn app.main.application_entry.main:app --reload
```

API available at `http://localhost:8000` — interactive docs at `/docs`

### Start the frontend

```bash
cd frontend
npm run dev
```

Dashboard available at `http://localhost:5173`

---

## Run with Docker Compose

```bash
cd backend
docker compose -f deployment/docker/docker-compose.yml up --build
```

---

## API Quick-start

### 1. Submit a content request

```bash
curl -X POST http://localhost:8000/api/v1/content \
  -H "Content-Type: application/json" \
  -d '{"content_type": "blog", "request": "Write a blog post about AI in healthcare"}'
# → {"task_id": "<uuid>", "status": "started"}
```

### 2. Stream real-time events (WebSocket)

Connect before or after submitting:

```
ws://localhost:8000/ws/<task_id>
```

### 3. Check workflow status

```bash
curl http://localhost:8000/api/v1/content/<task_id>/status
```

### 4. Submit human approval (when workflow pauses at human gate)

```bash
curl -X POST http://localhost:8000/api/v1/content/<task_id>/decision \
  -H "Content-Type: application/json" \
  -d '{"decision": "approved", "comments": "Looks good"}'
```

### 5. Health check

```bash
curl http://localhost:8000/api/v1/health
```

---

## Project structure

```
backend/
├── app/
│   ├── api/v1/              # REST routes, request/response models
│   ├── services/
│   │   ├── agents/          # coordinator, writer, researcher, compliance,
│   │   │                    #   reviewer, human_gate, publisher  (stubs)
│   │   └── orchestration/   # graph_builder (LangGraph), streaming_service
│   ├── datamodels/          # Pydantic/TypedDict schemas (state, review, …)
│   ├── core/                # config, LLM client manager, logging, exceptions
│   ├── websocket/           # ConnectionManager + WS route handler
│   └── main/                # FastAPI app entry point + lifespan
└── deployment/docker/       # Dockerfile + docker-compose.yml

frontend/
├── src/
│   ├── api/client.ts           # REST API calls (fetch)
│   ├── hooks/useTaskStream.ts  # WebSocket + status polling, all task state
│   ├── types/workflow.ts       # TypeScript interfaces
│   └── components/
│       ├── SubmitForm.tsx         # Content request form
│       ├── WorkflowGraph.tsx      # Node-by-node execution visualization
│       ├── ReviewerPanel.tsx      # Score + criteria breakdown
│       ├── HumanGatePanel.tsx     # Approve / request changes UI
│       ├── EventLog.tsx           # Live streaming event log
│       └── StatusBanner.tsx       # Workflow status bar
└── vite.config.ts              # Proxy: /api → :8000, /ws → ws://:8000
```

---

## Key design decisions

| Concern | Approach |
|---|---|
| Graph memory | `MemorySaver` — in-process checkpointer, state lives for the lifetime of the server process |
| LLM clients | Singleton factory in `core/llm/llm_client_manager` — agents never instantiate clients directly |
| Streaming | `graph.astream_events()` piped to WebSocket via `ConnectionManager` |
| Layered arch | API layer has no business logic; all orchestration lives in `services/` |
| Human gate | POST `/content/{task_id}/decision` calls `graph.aupdate_state` then resumes with `ainvoke` |
| Reviewer loop guard | `max_review_iterations=5`; escalates to human gate if exceeded |
