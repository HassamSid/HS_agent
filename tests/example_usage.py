"""Example usage of the PersonalAgent FastAPI server."""

import requests
from pprint import pprint


BASE_URL = "http://127.0.0.1:8000"


def chat_with_agent():
    """Chat interactively with the LLM agent."""
    print("=" * 60)
    print("Chat with PersonalAgent")
    print("=" * 60)
    
    history = []
    
    while True:
        user_input = input("\nYou: ").strip()
        
        if user_input.lower() in ("quit", "exit"):
            break
        
        payload = {
            "message": user_input,
            "history": history
        }
        
        response = requests.post(
            f"{BASE_URL}/chat",
            json=payload,
            timeout=120
        )
        
        if response.status_code == 200:
            print(f"Agent: {response.text}")
            
            # Add to history for context
            history.append({"role": "user", "content": user_input})
            history.append({"role": "assistant", "content": response.text})
        else:
            print(f"Error: {response.status_code} - {response.text}")


def give_task():
    """Give a task to the agent."""
    print("=" * 60)
    print("Give Task to PersonalAgent")
    print("=" * 60)
    
    tasks = [
        "Search the web for recent news about Python AI libraries.",
        "Write a simple Python script that calculates Fibonacci numbers up to n.",
        "Explain how decorators work in Python with an example."
    ]
    
    for i, task in enumerate(tasks, 1):
        print(f"\n--- Task {i}: {task} ---")
        
        # Use default model (from global setting or environment)
        payload = {
            "task": task,
            "max_steps": 10,
            # No explicit model - uses current global/default
        }
        
        response = requests.post(
            f"{BASE_URL}/task",
            json=payload,
            timeout=120
        )
        
        if response.status_code == 200:
            pprint(response.text[:500])
        else:
            print(f"Error: {response.status_code} - {response.text}")


def give_task_with_override():
    """Give a task with explicit model override."""
    print("=" * 60)
    print("Give Task with Model Override")
    print("=" * 60)
    
    tasks = [
        "Search the web for recent news about Python AI libraries.",
        "Write a simple Python script that calculates Fibonacci numbers up to n."
    ]
    
    for i, task in enumerate(tasks, 1):
        print(f"\n--- Task {i} (with model override) ---")
        
        payload = {
            "task": task,
            "max_steps": 10,
            "model": os.environ.get("MODEL", "google/gemma-4-e4b"),  # Override explicitly
        }
        
        response = requests.post(
            f"{BASE_URL}/task",
            json=payload,
            timeout=120
        )
        
        if response.status_code == 200:
            pprint(response.text[:500])
        else:
            print(f"Error: {response.status_code} - {response.text}")


def interactive_mode():
    """Run in interactive mode for testing."""
    import os
    
    while True:
        print("\n" + "=" * 60)
        print("PersonalAgent Server Menu")
        print("=" * 60)
        print("1. Chat with the agent")
        print("2. Give a task to the agent")
        print("3. Exit")
        
        choice = input("\nYour choice: ").strip()
        
        if choice == "1":
            chat_with_agent()
        elif choice == "2":
            give_task()
        elif choice == "3":
            break
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    interactive_mode()
