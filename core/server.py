import json, os, sys
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


# --- Pydantic models for request/response validation ---

class ChatRequest(BaseModel):
    """Chat message with optional conversation history."""
    message: str = Field(..., description="The user's message to send to the LLM")
    history: list[dict] = Field(default_factory=list, description="Previous conversation context (optional)")


class TaskRequest(BaseModel):
    """Task request with model and base URL overrides."""
    task: str = Field(..., description="The task description for the agent")
    max_steps: int = Field(default=15, ge=1, le=50, description="Maximum steps for the agent (default: 15)")
    # Optional per-request overrides - these take precedence over global settings
    model: str | None = Field(None, description="Model to use for this request (overrides global MODEL setting)")
    base_url: str | None = Field(None, description="Base URL to use for this request (overrides global LLM_BASE_URL)")


class ModelConfig(BaseModel):
    """Configuration for the model endpoint."""
    model: str = Field(..., min_length=1, max_length=256, description="The LLM model name/identifier")


class BaseURLConfig(BaseModel):
    """Configuration for the base URL endpoint."""
    base_url: str = Field(..., min_length=1, max_length=512, description="The LLM API base URL (e.g., http://localhost:1234/v1)")
from openai import OpenAI

# Import the agent logic from Agent.py
sys.path.insert(0, str(Path(__file__).parent))
from Agent import (
    BASE_URL, API_KEY, 
    MAX_STEPS, MAX_OUTPUT_CHARS,
    run_agent, TOOL_SCHEMAS, SYSTEM_PROMPT
)

# Global model selection - can be set via environment variable or config
DEFAULT_MODEL = os.environ.get("MODEL", "google/gemma-4-e4b")

# Global base URL - can be set via environment variable or config
DEFAULT_BASE_URL = os.environ.get("LLM_BASE_URL", "http://26.115.78.248:1234/v1")

app = FastAPI(title="PersonalAgent LLM Server", version="0.1.0")


# --- Pydantic models for request/response validation ---

class ChatRequest(BaseModel):
    message: str
    history: Optional[list] = None  # previous conversation context (optional)

class TaskRequest(BaseModel):
    """Task request with optional model override."""
    task: str
    max_steps: int = MAX_STEPS
    # If not provided, uses the global DEFAULT_MODEL setting
    model: Optional[str] = None

def get_model_for_task(request: TaskRequest) -> str:
    """Determine which model to use for a given task."""
    if request.model is not None:
        return request.model
    return DEFAULT_MODEL


def set_global_base_url(url: str):
    """Set the global base URL for all subsequent requests."""
    global DEFAULT_BASE_URL
    DEFAULT_BASE_URL = url


def get_current_base_url() -> str:
    """Return the current global base URL setting."""
    return DEFAULT_BASE_URL


def get_base_url_for_request(request: TaskRequest | ChatRequest) -> str:
    """Determine which base URL to use for a given request.
    
    If 'base_url' is provided in the request, it overrides the global setting.
    Otherwise uses the DEFAULT_BASE_URL from environment variable "LLM_BASE_URL".
    """
    if hasattr(request, 'base_url') and request.base_url is not None:
        return request.base_url
    return DEFAULT_BASE_URL


# --- Helper to run the agent with a given goal ---

def execute_agent(goal: str, max_steps: int = MAX_STEPS) -> str:
    """Run the agent loop and return the final response."""
    try:
        result = run_agent(goal)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent execution failed: {str(e)}")


def get_current_model() -> str:
    """Return the current model setting (from environment or default)."""
    return DEFAULT_MODEL


def set_global_model(model_name: str):
    """Set the global model for all subsequent requests.
    
    This can be called from a config file or via an admin endpoint.
    """
    global DEFAULT_MODEL
    DEFAULT_MODEL = model_name


# --- API Endpoints ---

@app.get("/")
async def root():
    """Health check endpoint."""
    return {"status": "online", "service": "PersonalAgent LLM Server"}


@app.post("/chat", response_model=str)
async def chat_with_llm(request: ChatRequest):
    """
    Send a message to the LLM and get a response.
    
    The agent will use its tools (read_file, write_file, list_files, web_search)
    to help complete your request based on the conversation history.
    
    Model selection:
    - If `model` is provided in the request, it overrides the global setting
    - Otherwise uses the DEFAULT_MODEL from environment variable "MODEL"
    
    Base URL selection:
    - If `base_url` is provided in the request, it overrides the global setting
    - Otherwise uses the DEFAULT_BASE_URL from environment variable "LLM_BASE_URL"
    """
    model_to_use = get_model_for_task(request) if hasattr(request, 'model') else DEFAULT_MODEL
    base_url_to_use = get_base_url_for_request(request) if hasattr(request, 'base_url') else DEFAULT_BASE_URL
    
    # Build the full goal string from history + new message
    if request.history:
        context = "\n".join(f"User: {h['content']}" for h in request.history)
        user_msg = f"\n\nAssistant: {request.message}"
    else:
        context = ""
        user_msg = request.message

    # The agent's goal is to respond to the user message
    goal = f"""You are a helpful AI assistant. Respond to this user message using your tools if needed.

{context}

User: {user_msg}

Assistant:"""

    result = execute_agent(goal)
    return result


@app.post("/task", response_model=str)
async def give_task_to_llm(request: TaskRequest):
    """
    Give a task to the LLM agent and get the completed result.
    
    The agent will use its tools (read_file, write_file, list_files, web_search)
    to complete the given task.
    
    Model selection:
    - If `model` is provided in the request, it overrides the global setting
    - Otherwise uses the DEFAULT_MODEL from environment variable "MODEL"
    
    Base URL selection:
    - If `base_url` is provided in the request, it overrides the global setting
    - Otherwise uses the DEFAULT_BASE_URL from environment variable "LLM_BASE_URL"
    """
    model_to_use = get_model_for_task(request)
    base_url_to_use = get_base_url_for_request(request)
    
    goal = f"""Complete this task using your available tools:

Task: {request.task}

You can use these tools: read_file, write_file, list_files, web_search."""

    result = execute_agent(goal, max_steps=request.max_steps)
    return result


@app.get("/health")
async def health_check():
    """Simple health check endpoint."""
    return {
        "healthy": True,
        "current_model": DEFAULT_MODEL,
        "base_url": DEFAULT_BASE_URL
    }


@app.get("/config/model", response_model=dict)
async def get_global_model_config():
    """Get the current global model setting."""
    return {"model": DEFAULT_MODEL}


class ModelConfig(BaseModel):
    """Configuration for the model endpoint."""
    model: str = Field(..., min_length=1, max_length=256, description="The LLM model name/identifier")


@app.post("/config/model", response_model=dict)
async def set_global_model(request: ModelConfig):
    """Set the global model for all subsequent requests.
    
    This is like setting an API key - once set, it applies to all tasks until changed again.
    
    Args:
        request: A Pydantic model with a 'model' field containing the LLM model name
        
    Returns:
        Confirmation message and the new model value
    """
    new_model = request.model
    return {"message": f"Global model set to: {new_model}", "current_model": new_model}


@app.get("/config/base_url", response_model=dict)
async def get_global_base_url_config():
    """Get the current global base URL setting."""
    return {"base_url": DEFAULT_BASE_URL}


class BaseURLConfig(BaseModel):
    """Configuration for the base URL endpoint."""
    base_url: str = Field(..., min_length=1, max_length=512, description="The LLM API base URL (e.g., http://localhost:1234/v1)")


@app.post("/config/base_url", response_model=dict)
async def set_global_base_url(request: BaseURLConfig):
    """Set the global base URL for all subsequent requests.
    
    This is like setting a new API endpoint - once set, it applies to all tasks until changed again.
    
    Args:
        request: A Pydantic model with a 'base_url' field containing the LLM API URL
        
    Returns:
        Confirmation message and the new base URL value
    """
    new_base_url = request.base_url
    # Update the module-level variable directly
    DEFAULT_BASE_URL = new_base_url
    return {"message": f"Global base URL set to: {new_base_url}", "current_base_url": new_base_url}


@app.get("/config")
async def get_all_config():
    """Get all configuration settings."""
    return {
        "model": DEFAULT_MODEL,
        "base_url": DEFAULT_BASE_URL,
        "max_steps": MAX_STEPS
    }


# --- If run directly ---
if __name__ == "__main__":
    import uvicorn
    
    # Optionally load config from file before starting server
    config_file = os.environ.get("CONFIG_FILE", "config.json")
    if Path(config_file).exists():
        print(f"Loading configuration from {config_file}...")
        from config_loader import load_config_from_file
        load_config_from_file(config_file)
    
    port = int(os.environ.get("PORT", 8000))
    host = os.environ.get("HOST", "127.0.0.1")
    print(f"Starting server at http://{host}:{port}")
    uvicorn.run(app, host=host, port=port)
