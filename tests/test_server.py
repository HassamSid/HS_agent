"""Test script for the PersonalAgent FastAPI server."""

import requests
from pprint import pprint


BASE_URL = "http://127.0.0.1:8000"


def test_health():
    """Test health endpoint."""
    response = requests.get(f"{BASE_URL}/health")
    print("Health check:", response.json())


def test_chat():
    """Test chat endpoint."""
    payload = {
        "message": "Hello! Tell me about Python programming.",
        "history": []
    }
    response = requests.post(
        f"{BASE_URL}/chat",
        json=payload,
        timeout=120  # LLM calls can take a while
    )
    print("\nChat Response:")
    pprint(response.text[:500])


def test_task():
    """Test task endpoint."""
    payload = {
        "task": "Search the web for recent developments in AI and summarize them.",
        "max_steps": 10,
        "model": MODEL
    }
    response = requests.post(
        f"{BASE_URL}/task",
        json=payload,
        timeout=120
    )
    print("\nTask Response:")
    pprint(response.text[:500])


def test_chat_with_history():
    """Test chat with conversation history."""
    payload = {
        "message": "What are the latest trends in machine learning?",
        "history": [
            {"role": "user", "content": "Tell me about AI."},
            {"role": "assistant", "content": "AI is transforming many industries..."}
        ]
    }
    response = requests.post(
        f"{BASE_URL}/chat",
        json=payload,
        timeout=120
    )
    print("\nChat with History Response:")
    pprint(response.text[:500])


if __name__ == "__main__":
    import os
    
    # Get model from environment or use default
    MODEL = os.environ.get("LLM_MODEL", "google/gemma-4-e4b")
    
    print("=" * 60)
    print("Testing PersonalAgent FastAPI Server")
    print("=" * 60)
    
    try:
        test_health()
        test_chat()
        test_task()
        test_chat_with_history()
    except requests.exceptions.ConnectionError as e:
        print(f"\n❌ Could not connect to server at {BASE_URL}")
        print("   Make sure the server is running: python server.py")
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
