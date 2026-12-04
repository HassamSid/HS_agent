"""Demonstration of model selection in PersonalAgent server."""

import requests
from pprint import pprint


BASE_URL = "http://127.0.0.1:8000"


def demo_model_selection():
    """Show how model selection works at different levels."""
    
    print("=" * 60)
    print("Model Selection Demo")
    print("=" * 60)
    
    # 1. Check current global model
    print("\n[1] Current Global Model:")
    response = requests.get(f"{BASE_URL}/config/model")
    pprint(response.json())
    
    # 2. Set a new global model
    print("\n[2] Setting global model to 'llama-3.1:8b'...")
    payload = {"model": "llama-3.1:8b"}
    response = requests.post(f"{BASE_URL}/config/model", json=payload)
    pprint(response.json())
    
    # 3. Verify the change
    print("\n[3] Verifying new model:")
    response = requests.get(f"{BASE_URL}/config/model")
    pprint(response.json())
    
    # 4. Give a task - it will use the global model (unless overridden)
    print("\n[4] Giving a task with default model selection:")
    payload = {
        "task": "Explain quantum computing in simple terms.",
        "max_steps": 5
    }
    response = requests.post(f"{BASE_URL}/task", json=payload)
    pprint(response.text[:300])
    
    # 5. Override model per-request
    print("\n[5] Giving a task with explicit model override:")
    payload = {
        "task": "Write a Python function to calculate factorial.",
        "max_steps": 5,
        "model": "google/gemma-4-e4b"  # Override!
    }
    response = requests.post(f"{BASE_URL}/task", json=payload)
    pprint(response.text[:300])
    
    # 6. Reset to default
    print("\n[6] Resetting global model back to default:")
    payload = {"model": "google/gemma-4-e4b"}
    response = requests.post(f"{BASE_URL}/config/model", json=payload)
    pprint(response.json())


def demo_config_endpoint():
    """Show the config endpoint that returns all settings."""
    
    print("\n" + "=" * 60)
    print("Config Endpoint Demo")
    print("=" * 60)
    
    response = requests.get(f"{BASE_URL}/config")
    pprint(response.json())


if __name__ == "__main__":
    demo_model_selection()
    demo_config_endpoint()
