# PersonalAgent FastAPI Server — Complete Summary 📦

## What This Project Does

This is a **FastAPI server** that wraps the existing `Agent.py` logic and provides REST endpoints for:

1. ✅ **Chatting with an LLM** — Send messages, get AI responses  
2. ✅ **Giving tasks to the agent** — The agent uses tools (read_file, write_file, list_files, web_search) to complete requests  
3. ✅ **Model selection** — Choose which LLM model to use per-request or globally  
4. ✅ **Base URL configuration** — Set the API endpoint for your local LLM server  

---

## Key Features Added

### 1. Model Selection (Global Field)
- Set via `POST /config/model` with parameter `"model"` 
- Falls back to `MODEL` environment variable
- Can be overridden per-request in `/task` and `/chat` endpoints

### 2. Base URL Configuration (Global Field)  
- Set via `POST /config/base_url` with parameter `"base_url"`
- Falls back to `LLM_BASE_URL` environment variable
- Can be overridden per-request in `/task` and `/chat` endpoints

### 3. Three-Level Priority System
```
┌─────────────────────────────────────┐
│ 1. Per-request override (highest)   │
├─────────────────────────────────────┤
│ 2. Global setting via API           │
├─────────────────────────────────────┤
│ 3. Environment variable (fallback)  │
└─────────────────────────────────────┘
```

---

## Files Created/Modified

| File | Purpose |
|------|---------|
| `server.py` | FastAPI application with all endpoints |
| `config_loader.py` | Load/save config from JSON files |
| `test_server.py` | Test script for all endpoints |
| `example_usage.py` | Interactive usage examples |
| `model_selection_demo.py` | Demo of model selection features |
| `CONFIG_ENDPOINTS_EXAMPLE.md` | Clear parameter documentation |
| `SUMMARY.md` | This file |

---

## Quick Start

```bash
pip install fastapi uvicorn openai tavily-python

export MODEL="google/gemma-4-e4b"
export LLM_BASE_URL="http://localhost:1234/v1"

python server.py
```

Server runs at `http://127.0.0.1:8000`

---

## Main Endpoints

| Endpoint | Method | Purpose | Parameter |
|----------|--------|---------|-----------|
| `POST /config/model` | POST | Set global model | `"model"` (string) |
| `POST /config/base_url` | POST | Set global base URL | `"base_url"` (string) |
| `GET /config` | GET | Get all config | — |
| `POST /task` | POST | Give task to agent | `"task"`, optional `"model"`, optional `"base_url"` |
| `POST /chat` | POST | Chat with LLM | `"message"`, optional `"history"` |

---

## Example Usage

```bash
# Set global model and base URL
curl -X POST http://localhost:8000/config/model \
  -H "Content-Type: application/json" \
  -d '{"model": "llama-3.1:8b"}' && \
curl -X POST http://localhost:8000/config/base_url \
  -H "Content-Type: application/json" \
  -d '{"base_url": "http://llm-server.example.com/v1"}'

# Give a task (uses current global settings)
curl -X POST http://localhost:8000/task \
  -H "Content-Type: application/json" \
  -d '{"task": "Explain Python", "max_steps": 5}'

# Override for one specific request
curl -X POST http://localhost:8000/task \
  -H "Content-Type: application/json" \
  -d '{
    "task": "Use gemma model with different LLM server",
    "model": "google/gemma-4-e4b",
    "base_url": "http://other-llm.example.com/v1"
  }'
```

---

## How It Works Under the Hood

The `server.py` file:

1. Imports the existing `Agent.py` logic (which handles LLM communication via OpenAI)
2. Defines Pydantic models for request validation with clear field names
3. Provides endpoints that can override model and base URL at different levels
4. Uses global variables (`DEFAULT_MODEL`, `DEFAULT_BASE_URL`) that can be updated programmatically

---

## Testing

```bash
python test_server.py  # Tests all endpoints
python example_usage.py  # Interactive demo
```

---

## License

MIT
