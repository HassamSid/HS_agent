import json, os, sys
from pathlib import Path

from openai import OpenAI
from tavily import TavilyClient

BASE_URL = os.environ.get("LLM_BASE_URL", "http://26.115.78.248:1234/v1")
MODEL = os.environ.get("LLM_MODEL", "deepseek-v4-pro-qwen3.5-9b-mtp")
API_KEY = os.environ.get("LLM_API_KEY", "not_needed")

WORKSPACE = Path("workspace").resolve()
WORKSPACE.mkdir(exist_ok=True)
print(f"Workspace folder: {WORKSPACE}")

MAX_STEPS = 15
MAX_OUTPUT_CHARS = 20_000
REQUIRE_APPROVAL_FOR_WRITES = True
TAVILY_API_KEY = os.environ.get("TAVILY_API_KEY", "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")
print(f"Tavily API Key: {TAVILY_API_KEY}")

TAVILY_CLIENT = TavilyClient(api_key=TAVILY_API_KEY)

SYSTEM_PROMPT = (
    "You are a helpful agent that can read, write, and list files in a workspace folder."
    "You can also search the web for information. You have access to the web search tool, which can be used to find information online."
    "Use the tools to complete the user's goal. Check what exists before overwriting."
    "When you are finished, reply with a short summary of what you did."
)

def safe_path(relative: str) -> Path:
    """Resolve a path and make sure it stays inside the workspace."""
    p = (WORKSPACE / relative).resolve()
    if not p.is_relative_to(WORKSPACE):
        raise ValueError(f"Path {relative} is outside the workspace")
    return p

def read_file(path: str) -> str:
    text = safe_path(path).read_text(encoding="utf-8")
    if len(text) > MAX_OUTPUT_CHARS:
        text = text[:MAX_OUTPUT_CHARS] + "\n\n[TRUNCATED]"
    return text

def write_file(path: str , content: str) -> str:
    p = safe_path(path)
    if REQUIRE_APPROVAL_FOR_WRITES:
        answer = input(f"\nAllow write to '{path}' ({len(content)} chars)? [y/N] ")
        if answer.strip().lower() != "y":
            return "Write denied by user."
    
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    
    return f"Wrote {len(content)} characters to {path}."

def list_files(path: str = ".") -> str:
    p = safe_path(path)
    entries = sorted(
        f"{'[dir] ' if e.is_dir() else ''}{e.relative_to(WORKSPACE)}"
        for e in p.iterdir()
    )
    return "\n".join(entries) or "(empty)"

def web_search(query: str) -> str:
    response = TAVILY_CLIENT.search(query)
    return response

TOOL_FUNCTIONS = {
    "read_file": read_file,
    "write_file": write_file,
    "list_files": list_files,
    "web_search": web_search,
}
 
# OpenAI-style tool schema: each tool is wrapped in {"type": "function", ...}
TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a text file from the workspace and return its contents.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string", "description": "Relative file path"}},
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Create or overwrite a text file in the workspace.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Relative file path"},
                    "content": {"type": "string", "description": "Full file contents"},
                },
                "required": ["path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List files and folders in a workspace directory.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string", "description": "Relative directory, default '.'"}},
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Search the web for information.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string", "description": "Search query"}},
                "required": ["query"],
            },
        },
    }
]
 
# ----------------------------------------------------------- agent loop ----
 
def run_tool_call(tool_call) -> str:
    """Execute one tool call; return output (or an error string for the model)."""
    name = tool_call.function.name
    if name not in TOOL_FUNCTIONS:
        return f"Error: unknown tool '{name}'"
    try:
        # Arguments arrive as a JSON *string*; small models sometimes emit bad JSON.
        args = json.loads(tool_call.function.arguments or "{}")
        return TOOL_FUNCTIONS[name](**args)
    except json.JSONDecodeError as e:
        return f"Error: tool arguments were not valid JSON ({e}). Try again."
    except Exception as e:
        return f"Error: {e}"
 
 
def run_agent(goal: str) -> str:
    client = OpenAI(base_url=BASE_URL, api_key=API_KEY)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": goal},
    ]
 
    for step in range(1, MAX_STEPS + 1):
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOL_SCHEMAS,
            temperature=0.2,  # lower temperature = more reliable tool calls
        )
        msg = response.choices[0].message
 
        # No tool calls -> the model is done.
        if not msg.tool_calls:
            return msg.content or ""
 
        # Record the assistant turn (including its tool calls) in the history.
        messages.append({
            "role": "assistant",
            "content": msg.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                }
                for tc in msg.tool_calls
            ],
        })
 
        # Run each tool and append results as role="tool" messages.
        for tc in msg.tool_calls:
            print(f"[step {step}] {tc.function.name}({tc.function.arguments})")
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": run_tool_call(tc),
            })
 
    return f"Stopped after {MAX_STEPS} steps without finishing."
 
 
if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit('Usage: python Agent.py "your goal here"')
    print("\n" + run_agent(" ".join(sys.argv[1:])))