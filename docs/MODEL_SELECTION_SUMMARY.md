# Model Selection in PersonalAgent Server 🎯

## Overview

The server now supports **three levels** of model selection, from most specific to least:

1. **Per-request override** (highest priority)
2. **Global model setting** (applies to all requests)
3. **Environment variable default** (fallback)

---

## How It Works

### 1. Per-Request Override (`POST /task`)

When you send a task, you can include an explicit `model` field:

```json
{
  "task": "Explain quantum computing",
  "max_steps": 10,
  "model": "llama-3.1:8b"  // ← Override for this request only
}
```

This model is used **only** for this specific task.

### 2. Global Model Setting (`POST /config/model`)

Set a default model that applies to all subsequent requests until changed again:

```bash
curl -X POST http://localhost:8000/config/model \
  -H "Content-Type: application/json" \
  -d '{"model": "google/gemma-4-e4b"}'
```

Response:
```json
{"message": "Global model set to: google/gemma-4-e4b", "current_model": "google/gemma-4-e4b"}
```

### 3. Environment Variable Default (`MODEL`)

If no global setting is configured, the server falls back to the `MODEL` environment variable:

```bash
export MODEL="llama-3.1:8b"
python server.py
```

---

## API Endpoints for Model Management

| Endpoint | Method | Description |
|----------|--------|-------------|
| `GET /config/model` | GET | Get current global model |
| `POST /config/model` | POST | Set new global model |
| `GET /config` | GET | Get all configuration settings |

---

## Example Usage

### Setting the Global Model via API

```bash
# Check current model
curl http://localhost:8000/config/model

# Set a new model for all requests
curl -X POST http://localhost:8000/config/model \
  -H "Content-Type: application/json" \
  -d '{"model": "llama-3.1:8b"}'

# Verify the change
curl http://localhost:8000/config/model
```

### Giving Tasks with Model Selection

```python
import requests

BASE = "http://127.0.0.1:8000"

# Task using global model (no explicit model field)
response = requests.post(f"{BASE}/task", json={
    "task": "Explain Python decorators",
    "max_steps": 5
})

# Task with explicit override
response = requests.post(f"{BASE}/task", json={
    "task": "Write a Fibonacci script",
    "model": "google/gemma-4-e4b"  # ← Override!
})
```

### Using Config File (config.json)

Create `config.json`:
```json
{
  "model": "llama-3.1:8b",
  "base_url": "http://localhost:1234/v1",
  "max_steps": 15
}
```

Then load it on startup:
```bash
python server.py
```

The config file is automatically loaded if `config.json` exists.

---

## Configuration Hierarchy (Priority Order)

When determining which model to use for a request:

```
┌─────────────────────────────────────┐
│ 1. Per-request 'model' field        │ ← Highest priority
├─────────────────────────────────────┤
│ 2. Global model (POST /config/model)│
├─────────────────────────────────────┤
│ 3. MODEL environment variable       │
└─────────────────────────────────────┘ ← Lowest priority
```

---

## Benefits of This Design

✅ **Flexibility**: Override per-request when needed  
✅ **Consistency**: Set once globally for all tasks  
✅ **Simplicity**: Environment variable as fallback  
✅ **Transparency**: All settings visible via `/config` endpoint  

---

## Complete Example Session

```bash
# 1. Start server with default model
export MODEL="llama-3.1:8b"
python server.py

# 2. Check current model
curl http://localhost:8000/config/model

# 3. Give a task (uses global/default model)
curl -X POST http://localhost:8000/task \
  -H "Content-Type: application/json" \
  -d '{"task": "Hello world"}'

# 4. Override for one specific task
curl -X POST http://localhost:8000/task \
  -H "Content-Type: application/json" \
  -d '{"task": "Use gemma model", "model": "google/gemma-4-e4b"}'

# 5. Reset global model back to default
curl -X POST http://localhost:8000/config/model \
  -H "Content-Type: application/json" \
  -d '{"model": "llama-3.1:8b"}'
```

---

## License

MIT
