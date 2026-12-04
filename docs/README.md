# PersonalAgent LLM Server 🚀

A FastAPI-based server that provides endpoints for chatting with an LLM and giving tasks to the agent. The agent can use tools like file reading/writing, web searching, and directory listing to complete user requests.

## Features

- **Chat Endpoint** - Send messages and get AI responses
- **Task Endpoint** - Give the agent a task to complete using its tools
- **Conversation History Support** - Maintain context across multiple chat turns
- **Tool Integration** - The agent can read files, write files, list directories, and search the web

## Quick Start

1. **Install dependencies:**
```bash
pip install fastapi uvicorn openai tavily-python
```

2. **Set environment variables (optional):**
```bash
export LLM_BASE_URL="http://localhost:1234/v1"  # Your local LLM server
export MODEL="google/gemma-4-e4b"               # Default model to use
export LLM_API_KEY="your-api-key"                # If needed
export TAVILY_API_KEY="tvly-dev-your-key"        # For web search
```

3. **Run the server:**
```bash
python server.py
```

The server will start at `http://127.0.0.1:8000`

## API Endpoints

### Health Check & Configuration
```
GET /health           → {"healthy": true, "current_model": "...", "base_url": "..."}
GET /config           → All configuration settings (model + base_url)
GET /config/model     → Current global model setting
POST /config/model    → Set the global model for all subsequent requests

GET /config/base_url  → Current global base URL setting  
POST /config/base_url → Set the global base URL for all subsequent requests
```

**Setting the Global Model:**
```bash
# Get current model
curl http://localhost:8000/config/model

# Set a new model (the 'model' parameter is required)
curl -X POST http://localhost:8000/config/model \
  -H "Content-Type: application/json" \
  -d '{"model": "google/gemma-4-e4b"}'

# Response: {"message": "Global model set to: google/gemma-4-e4b", "current_model": "google/gemma-4-e4b"}
```

**Setting the Global Base URL:**
```bash
# Get current base URL  
curl http://localhost:8000/config/base_url

# Set a new base URL (the 'base_url' parameter is required)
curl -X POST http://localhost:8000/config/base_url \
  -H "Content-Type: application/json" \
  -d '{"base_url": "http://llm-server.example.com/v1"}'

# Response: {"message": "Global base URL set to: http://llm-server.example.com/v1", "current_base_url": "http://llm-server.example.com/v1"}
```

**Get All Configuration:**
```bash
curl http://localhost:8000/config

# Response: {"model": "...", "base_url": "...", "max_steps": 15}
```

### Chat with LLM
```
POST /chat
Content-Type: application/json

{
  "message": "Your message here",
  "history": [
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."}
  ]
}
```

**Response:** The AI's response string.

### Give Task to LLM (with Model & Base URL Selection)
```
POST /task
Content-Type: application/json

{
  "task": "Search the web for information about X and summarize it.",
  "max_steps": 10,
  "model": "google/gemma-4-e4b",     // Optional - overrides global MODEL setting
  "base_url": "http://llm.example.com/v1"  // Optional - overrides global LLM_BASE_URL
}
```

**Model & Base URL Selection Hierarchy:**
1. **Per-request override** (`model` or `base_url` field in request) → highest priority
2. **Global setting** (set via `POST /config/model` or `POST /config/base_url`) → applies to all requests  
3. **Environment variable** (`MODEL` or `LLM_BASE_URL`) → default fallback

**Response:** The completed task result.

## Available Tools (used by the agent)

| Tool | Description |
|------|-------------|
| `read_file` | Read a text file from workspace |
| `write_file` | Create/overwrite a file (requires approval) |
| `list_files` | List files in a directory |
| `web_search` | Search the web via Tavily API |

## Testing

Run the test script:
```bash
python test_server.py
```

This will test all endpoints and show sample responses.

### Example Usage with Model & Base URL Configuration

```bash
# 1. Check current configuration
curl http://localhost:8000/config

# 2. Set global model and base URL
curl -X POST http://localhost:8000/config/model \
  -H "Content-Type: application/json" \
  -d '{"model": "llama-3.1:8b"}' && \
curl -X POST http://localhost:8000/config/base_url \
  -H "Content-Type: application/json" \
  -d '{"base_url": "http://localhost:1234/v1"}'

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

### Example with Config File (config.json)

Create `config.json`:
```json
{
  "model": "google/gemma-4-e4b",
  "base_url": "http://localhost:1234/v1",
  "max_steps": 15
}
```

Then load it on startup:
```bash
python server.py
```

The config file is automatically loaded if `config.json` exists.

## Architecture

- **server.py** - FastAPI application with endpoints
- **Agent.py** - Core agent logic using OpenAI's tool-calling framework
- **test.ipynb** - Jupyter notebook for testing Tavily search
- **workspace/** - Workspace directory where the agent can read/write files

## Customization

Edit `Agent.py` to:
- Change the default LLM base URL (line 7)
- Modify available tools (lines 67-125)
- Adjust system prompt (lines 23-28)

## License

MIT
