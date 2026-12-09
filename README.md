# PersonalAgent

A lightweight AI agent framework built in Python that enables a small local LLM model to act autonomously by using tools such as file reading, writing, directory listing, and web search.

## What It Does

This project wraps a local language model (e.g., lfm2.5-1.2b-instruct) with function-calling capabilities via the OpenAI-compatible API. The agent receives a goal description and iteratively calls tools to complete tasks such as:

- Reading files in your workspace
- Writing new files or modifying existing ones
- Listing directory contents
- Searching the web for information
- Reasoning across multiple steps until it completes its task

## Architecture Overview

The core logic lives in `Agent.py`. It follows this loop:

1. The user provides a goal as a command-line argument.
2. The system sends the current conversation history to the LLM along with tool schemas.
3. The LLM decides whether to call a tool or simply respond and stop.
4. If a tool is called, the result is appended to the message history and the next step begins.
5. This repeats up to `MAX_STEPS` (default 15) or until the model finishes without calling any tools.

## Requirements

- Python >= 3.14
- A local LLM server that speaks the OpenAI API (e.g., LM Studio at http://127.0.0.1:1234/v1)

Install dependencies with:

```bash
uv sync
# or equivalently:
pip install openai tavily-python
```

## Configuration

Create a `.env` file in the project root:

```ini
LLM_BASE_URL="http://127.0.0.1:1234/v1"
LLM_MODEL="any model"
TAVILY_API_KEY="tvly-dev-createyourown"
```

Adjust `LLM_BASE_URL` and `LLM_MODEL` if you are using a different local server or model. Update `TAVILY_API_KEY` with your own key from https://app.tavily.com/.

## How to Use

### Basic Usage

Run the agent with any natural language goal:

```bash
python Agent.py "Summarize workspace/notes.txt and write a summary to workspace/output.md."
```

The agent will:

- Read `workspace/notes.txt`
- Optionally search the web for related information
- Write a summary to `workspace/output.md`
- Print a brief conclusion when done

### Using list_files

You can ask the agent to explore your workspace:

```bash
python Agent.py "List all files in the workspace and tell me what each one contains."
```

### Modifying Behavior

Edit constants at the top of `Agent.py`:

- `MAX_STEPS` — maximum number of reasoning steps before giving up (default 15).
- `REQUIRE_APPROVAL_FOR_WRITES` — if true, the agent prompts you for approval before writing a file. Set to `False` in scripts where you trust the model completely.
- `MAX_OUTPUT_CHARS` — truncation threshold when reading very large files.

## Tools Reference

| Tool | Description | Parameters |
|------|-------------|------------|
| `read_file` | Read a text file from the workspace and return its contents. | `path` (string): relative path to the file |
| `write_file` | Create or overwrite a text file in the workspace. Requires approval if enabled. | `path` (string), `content` (string) |
| `list_files` | List files and folders in a workspace directory. | `path` (string, optional): relative directory path, defaults to `.` |
| `web_search` | Search the web for information using Tavily AI search. | `query` (string): the search query |

## Security Considerations

- All file paths are resolved against the workspace root. The `safe_path()` function raises an error if a path escapes the workspace directory.
- Writes require user approval by default (`REQUIRE_APPROVAL_FOR_WRITES = True`). Disable only when you fully trust the model and its outputs.
- Never use this agent with models that can generate arbitrary system prompts or execute shell commands unless you have explicit safeguards in place.

## Example Session

```bash
$ python Agent.py "Explain quantum entanglement in simple terms and write a short article to workspace/quantum_intro.md."

[step 1] web_search({"query": "quantum entanglement simple explanation"})
[step 2] write_file({"path": "workspace/quantum_intro.md", ...})

The agent has completed the task. A summary article is now available at workspace/quantum_intro.md.
```

## Example Output

Run this command to generate a quantum physics tutorial:

```bash
python Agent.py "Explain quantum entanglement in simple terms and write a short article to workspace/quantum_intro.md."
```

The agent will search the web, reason about the topic, and produce an educational markdown file at `workspace/quantum_intro.md`. See that file for a sample output.

## How to Clone

Clone this repository using git:

```bash
# Using HTTPS
git clone https://github.com/HassamSid/HS_agent.git
```

## Step-by-Step Setup Guide

### Prerequisites

Make sure you have the following installed on your system:

- Python 3.10 or higher (Python 3.14 recommended)
- Git for cloning
- A local LLM server running (e.g., LM Studio, Ollama, or any OpenAI-compatible API server)

### Step 1: Clone the Repository

```bash
git clone https://github.com/HassamSid/HS_agent.git
cd HS_agent
```

### Step 2: Create a Virtual Environment

It's recommended to use a virtual environment to isolate dependencies.

```bash
# Using uv (recommended)
uv sync

# Or using venv
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install openai tavily-python ipykernel
```

### Step 3: Configure the Environment

Create a `.env` file in the project root with your settings:

```ini
LLM_BASE_URL="http://127.0.0.1:1234/v1"
LLM_MODEL="any local model"
TAVILY_API_KEY="your_tavily_api_key_here"
```

- `LLM_BASE_URL`: Change this to point to your local LLM server endpoint.
- `LLM_MODEL`: Use the model name from your local LLM server.
- `TAVILY_API_KEY`: Get a free API key at https://app.tavily.com/ (no credit card required for development).

### Step 4: Start Your Local LLM Server

If you're using LM Studio or Ollama, ensure the server is running before proceeding. For example:

```bash
# With Ollama
ollama serve & ollama run lfm2.5-1.2b-instruct

# With LM Studio (start via GUI or CLI)
lmstudio-server --host 127.0.0.1 --port 1234
```

### Step 5: Run the Agent

Now you can invoke the agent with a natural language goal:

```bash
python Agent.py "Summarize workspace/notes.txt and write a summary to workspace/output.md."
```

You will see step-by-step tool calls as the model reasons through your request.

## License

This project is released under the MIT License, which means you are free to use, modify, distribute, and sublicense this software for any purpose, with or without fee. The only requirement is that you include the following attribution:

> **Attribution**: This work was inspired by and uses code from (https://github.com/HassamSid/HS_agent.git). If you use this project in your own work or publications, please cite the original repository.

If you use this project or its code in your research, blog post, or commercial product, please consider citing the original repository and giving proper credit.
