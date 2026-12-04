# Configuration Endpoints - Clear Examples 📋

## Overview

The server provides two configuration endpoints to control which LLM model and API base URL are used. Both endpoints accept a **single required parameter** in the JSON body.

---

## 1️⃣ `POST /config/model` — Set Global Model

### Purpose
Sets the default LLM model for all subsequent requests until changed again.

### Required Parameter
| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `model` | string (1-256 chars) | The LLM model name/identifier | `"google/gemma-4-e4b"` |

### Request Body
```json
{
  "model": "llama-3.1:8b"
}
```

### Response
```json
{
  "message": "Global model set to: llama-3.1:8b",
  "current_model": "llama-3.1:8b"
}
```

### Example Usage
```bash
# Set the global model
curl -X POST http://localhost:8000/config/model \
  -H "Content-Type: application/json" \
  -d '{"model": "google/gemma-4-e4b"}'

# Response: {"message": "Global model set to: google/gemma-4-e4b", "current_model": "google/gemma-4-e4b"}
```

---

## 2️⃣ `POST /config/base_url` — Set Global Base URL

### Purpose  
Sets the default LLM API base URL for all subsequent requests until changed again.

### Required Parameter
| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `base_url` | string (1-512 chars) | The LLM API endpoint URL | `"http://localhost:1234/v1"` |

### Request Body
```json
{
  "base_url": "http://llm-server.example.com/v1"
}
```

### Response
```json
{
  "message": "Global base URL set to: http://llm-server.example.com/v1",
  "current_base_url": "http://llm-server.example.com/v1"
}
```

### Example Usage
```bash
# Set the global base URL
curl -X POST http://localhost:8000/config/base_url \
  -H "Content-Type: application/json" \
  -d '{"base_url": "http://localhost:1234/v1"}'

# Response: {"message": "Global base URL set to: http://localhost:1234/v1", "current_base_url": "http://localhost:1234/v1"}
```

---

## 3️⃣ `GET /config` — Get All Configuration

### Purpose
Returns the current values for both model and base URL.

### Response
```json
{
  "model": "google/gemma-4-e4b",
  "base_url": "http://localhost:1234/v1",
  "max_steps": 15
}
```

---

## Complete Example Session

```bash
# 1. Check current configuration
curl http://localhost:8000/config
# → {"model": "...", "base_url": "...", "max_steps": 15}

# 2. Set both model and base URL globally
curl -X POST http://localhost:8000/config/model \
  -H "Content-Type: application/json" \
  -d '{"model": "llama-3.1:8b"}' && \
curl -X POST http://localhost:8000/config/base_url \
  -H "Content-Type: application/json" \
  -d '{"base_url": "http://llm-server.example.com/v1"}'

# 3. Give a task (uses current global settings)
curl -X POST http://localhost:8000/task \
  -H "Content-Type: application/json" \
  -d '{"task": "Explain Python", "max_steps": 5}'

# 4. Override for one specific request
curl -X POST http://localhost:8000/task \
  -H "Content-Type: application/json" \
  -d '{
    "task": "Use gemma model with different LLM server",
    "model": "google/gemma-4-e4b",
    "base_url": "http://other-llm.example.com/v1"
  }'

# 5. Reset global settings back to defaults
curl -X POST http://localhost:8000/config/model \
  -H "Content-Type: application/json" \
  -d '{"model": "google/gemma-4-e4b"}' && \
curl -X POST http://localhost:8000/config/base_url \
  -H "Content-Type: application/json" \
  -d '{"base_url": "http://26.115.78.248:1234/v1"}'
```

---

## Parameter Summary Table

| Endpoint | Method | Required Parameter | Example Value |
|----------|--------|-------------------|---------------|
| `POST /config/model` | POST | `"model"` (string) | `"llama-3.1:8b"` |
| `POST /config/base_url` | POST | `"base_url"` (string) | `"http://localhost:1234/v1"` |
| `GET /config` | GET | — (no parameters) | Returns current values |

---

## Key Points to Remember

✅ **Each endpoint has exactly ONE required parameter**  
- For `/config/model`: the `model` field  
- For `/config/base_url`: the `base_url` field  

❌ **Do NOT pass both in a single request** — use separate endpoints for clarity

📝 **The response echoes back what you set**, confirming the change was applied

---

## License
MIT
