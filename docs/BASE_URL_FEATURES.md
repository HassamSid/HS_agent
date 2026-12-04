# Base URL Configuration Features 🌐

## Overview

The server now supports **three levels** of base URL control, just like model selection:

1. **Per-request override** (highest priority)
2. **Global base URL setting** (applies to all requests)
3. **Environment variable default** (fallback)

---

## How It Works

### 1. Per-Request Override (`POST /task` or `POST /chat`)

When you send a task or chat request, you can include an explicit `base_url` field:

```json
{
  "task": "Explain quantum computing",
  "max_steps": 10,
  "base_url": "http://localhost:5678/v1"  // ← Override for this request only
}
```

This base URL is used **only** for this specific request.

### 2. Global Base URL Setting (`POST /config/base_url`)

Set a default base URL that applies to all subsequent requests until changed again:

```bash
curl -X POST http://localhost:8000/config/base_url \
  -H "Content-Type: application/json" \
  -d '{"base_url": "http://llm-server.example.com/v1"}'
```

Response:
```json
{"message": "Global base URL set to: http://llm-server.example.com/v1", "current_base_url": "http://llm-server.example.com/v1"}
```

### 3. Environment Variable Default (`LLM_BASE_URL`)

If no global setting is configured, the server falls back to the `LLM_BASE_URL` environment variable:

```bash
export LLM_BASE_URL="http://localhost:1234/v1"
python server.py
```

---

## API Endpoints for Base URL Management

| Endpoint | Method | Description |
|----------|--------|-------------|
| `GET /config/base_url` | GET | Get current global base URL |
| `POST /config/base_url` | POST | Set new global base URL |
| `GET /config` | GET | Get all configuration settings (includes both model and base_url) |

---

## Example Usage

### Setting the Global Base URL via API

```bash
# Check current base URL
curl http://localhost:8000/config/base_url

# Set a new base URL for all requests
curl -X POST http://localhost:8000/config/base_url \
  -H "Content-Type: application/json" \
  -d '{"base_url": "http://llm-server.example.com/v1"}'

# Verify the change
curl http://localhost:8000/config/base_url
```

### Giving Tasks with Base URL Selection

```python
import requests

BASE = "http://127.0.0.1:8000"

# Task using global base URL (no explicit base_url field)
response = requests.post(f"{BASE}/task", json={
    "task": "Explain Python decorators",
    "max_steps": 5
})

# Task with explicit override
response = requests.post(f"{BASE}/task", json={
    "task": "Write a Fibonacci script",
    "base_url": "http://different-llm.example.com/v1"  # ← Override!
})
```

### Using Config File (config.json)

Create `config.json`:
```json
{
  "model": "google/gemma-4-e4b",
  "base_url": "http://localhost:1234/v1",
  "max_steps": 15
}
```

The server automatically loads this file on startup if `config.json` exists.

---

## Configuration Hierarchy (Priority Order)

When determining which base URL to use for a request:

```
┌─────────────────────────────────────┐
│ 1. Per-request 'base_url' field     │ ← Highest priority
├─────────────────────────────────────┤
│ 2. Global base URL (POST /config/base_url)│
├─────────────────────────────────────┤
│ 3. LLM_BASE_URL environment variable   │
└─────────────────────────────────────┘ ← Lowest priority
```

---

## Complete Example Session

```bash
# 1. Start server with default base URL
export LLM_BASE_URL="http://localhost:1234/v1"
python server.py

# 2. Check current settings
curl http://localhost:8000/config

# 3. Give a task (uses global/default base URL)
curl -X POST http://localhost:8000/task \
  -H "Content-Type: application/json" \
  -d '{"task": "Hello world", "max_steps": 5}'

# 4. Override base URL for one specific request
curl -X POST http://localhost:8000/task \
  -H "Content-Type: application/json" \
  -d '{"task": "Use different LLM", "base_url": "http://other-llm.example.com/v1"}'

# 5. Reset global base URL back to default
curl -X POST http://localhost:8000/config/base_url \
  -H "Content-Type: application/json" \
  -d '{"base_url": "http://localhost:1234/v1"}'
```

---

## Benefits of This Design

✅ **Flexibility**: Override per-request when needed  
✅ **Consistency**: Set once globally for all tasks  
✅ **Simplicity**: Environment variable as fallback  
✅ **Transparency**: All settings visible via `/config` endpoint  

---

## Combined Configuration Example

```json
{
  "model": "google/gemma-4-e4b",
  "base_url": "http://localhost:1234/v1",
  "max_steps": 15,
  "tavily_api_key": "tvly-dev-your-key"
}
```

Both `model` and `base_url` can be set at any level (per-request, global, or environment) independently.

---

## License

MIT
