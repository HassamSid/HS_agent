"""Unit tests for PersonalAgent FastAPI server endpoints."""

import json
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from fastapi.testclient import TestClient

# Import the app from the parent directory (not relative)
import os
os.chdir(str(Path(__file__).parent.parent / "server.py").resolve().parent)  # Change to project root

# Use importlib to load the server module dynamically
import importlib.util
spec = importlib.util.spec_from_file_location("server", Path(__file__).parent.parent / "server.py")
server_module = importlib.util.module_from_spec(spec)
sys.modules["server"] = server_module
spec.loader.exec_module(server_module)

app = server_module.app


@pytest.fixture(scope="module")
def client():
    """Create a test client."""
    return TestClient(app)


class TestHealthEndpoint:
    """Tests for health check endpoint."""

    def test_health_returns_200(self, client):
        """Test that /health returns 200 OK."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "healthy" in data
        assert data["healthy"] is True

    def test_health_shows_current_model(self, client):
        """Test that /health includes current model."""
        response = client.get("/health")
        data = response.json()
        assert "current_model" in data
        # Model should be a non-empty string
        assert len(data["current_model"]) > 0

    def test_health_shows_base_url(self, client):
        """Test that /health includes base URL."""
        response = client.get("/health")
        data = response.json()
        assert "base_url" in data
        # Base URL should be a valid URL string
        assert len(data["base_url"]) > 0


class TestConfigEndpoints:
    """Tests for configuration endpoints."""

    def test_get_config_model(self, client):
        """Test GET /config/model returns current model."""
        response = client.get("/config/model")
        assert response.status_code == 200
        data = response.json()
        assert "model" in data
        assert len(data["model"]) > 0

    def test_set_config_model(self, client):
        """Test POST /config/model sets new model."""
        new_model = "test-model-123"
        payload = {"model": new_model}
        
        response = client.post("/config/model", json=payload)
        assert response.status_code == 200
        
        # Verify the change took effect
        verify_response = client.get("/config/model")
        data = verify_response.json()
        assert data["model"] == new_model

    def test_get_config_base_url(self, client):
        """Test GET /config/base_url returns current base URL."""
        response = client.get("/config/base_url")
        assert response.status_code == 200
        data = response.json()
        assert "base_url" in data
        # Should be a valid URL format
        assert len(data["base_url"]) > 0

    def test_set_config_base_url(self, client):
        """Test POST /config/base_url sets new base URL."""
        new_url = "http://test-llm.example.com/v1"
        payload = {"base_url": new_url}
        
        response = client.post("/config/base_url", json=payload)
        assert response.status_code == 200
        
        # Verify the change took effect
        verify_response = client.get("/config/base_url")
        data = verify_response.json()
        assert data["base_url"] == new_url

    def test_get_all_config(self, client):
        """Test GET /config returns all configuration."""
        response = client.get("/config")
        assert response.status_code == 200
        data = response.json()
        
        # Should include model and base_url
        assert "model" in data
        assert "base_url" in data
        assert "max_steps" in data


class TestTaskEndpoint:
    """Tests for task endpoint."""

    def test_task_returns_200(self, client):
        """Test that /task returns 200 OK with a response."""
        payload = {
            "task": "Hello world",
            "max_steps": 5
        }
        
        response = client.post("/task", json=payload)
        assert response.status_code == 200
        
        # Response should be a string (the agent's output)
        data = response.text
        assert isinstance(data, str)

    def test_task_with_default_model(self, client):
        """Test task uses default model when no override provided."""
        payload = {
            "task": "Simple test",
            "max_steps": 3
        }
        
        response = client.post("/task", json=payload)
        assert response.status_code == 200

    def test_task_with_model_override(self, client):
        """Test task accepts model override parameter."""
        payload = {
            "task": "Test with model override",
            "max_steps": 5,
            "model": "test-model-override"
        }
        
        response = client.post("/task", json=payload)
        assert response.status_code == 200

    def test_task_with_base_url_override(self, client):
        """Test task accepts base_url override parameter."""
        payload = {
            "task": "Test with base URL override",
            "max_steps": 5,
            "base_url": "http://test-llm.example.com/v1"
        }
        
        response = client.post("/task", json=payload)
        assert response.status_code == 200

    def test_task_with_max_steps_validation(self, client):
        """Test that max_steps is validated (min=1, max=50)."""
        # Test minimum value
        payload = {"task": "test", "max_steps": 1}
        response = client.post("/task", json=payload)
        assert response.status_code == 200
        
        # Test maximum value
        payload = {"task": "test", "max_steps": 50}
        response = client.post("/task", json=payload)
        assert response.status_code == 200

    def test_task_with_invalid_max_steps(self, client):
        """Test that max_steps outside range is rejected."""
        # Test value below minimum
        payload = {"task": "test", "max_steps": 0}
        response = client.post("/task", json=payload)
        
        # Should return 422 Unprocessable Entity for validation error
        assert response.status_code == 422

    def test_task_with_empty_task(self, client):
        """Test that empty task is rejected."""
        payload = {"task": "", "max_steps": 5}
        response = client.post("/task", json=payload)
        
        # Should return 422 for missing required field
        assert response.status_code == 422

    def test_task_with_none_model_override(self, client):
        """Test that model=None is accepted (uses default)."""
        payload = {
            "task": "test",
            "max_steps": 5,
            "model": None
        }
        
        response = client.post("/task", json=payload)
        assert response.status_code == 200

    def test_task_with_none_base_url_override(self, client):
        """Test that base_url=None is accepted (uses default)."""
        payload = {
            "task": "test",
            "max_steps": 5,
            "base_url": None
        }
        
        response = client.post("/task", json=payload)
        assert response.status_code == 200


class TestChatEndpoint:
    """Tests for chat endpoint."""

    def test_chat_returns_200(self, client):
        """Test that /chat returns 200 OK with a response."""
        payload = {
            "message": "Hello",
            "history": []
        }
        
        response = client.post("/chat", json=payload)
        assert response.status_code == 200
        
        # Response should be a string (the AI's reply)
        data = response.text
        assert isinstance(data, str)

    def test_chat_with_message(self, client):
        """Test chat with actual message content."""
        payload = {
            "message": "What is 2+2?",
            "history": []
        }
        
        response = client.post("/chat", json=payload)
        assert response.status_code == 200

    def test_chat_with_history(self, client):
        """Test chat with conversation history."""
        payload = {
            "message": "Follow up question",
            "history": [
                {"role": "user", "content": "Hello"},
                {"role": "assistant", "content": "Hi there!"}
            ]
        }
        
        response = client.post("/chat", json=payload)
        assert response.status_code == 200

    def test_chat_with_empty_history(self, client):
        """Test chat with empty history list."""
        payload = {
            "message": "Hello",
            "history": []
        }
        
        response = client.post("/chat", json=payload)
        assert response.status_code == 200

    def test_chat_with_none_history(self, client):
        """Test chat without history field (should use default)."""
        payload = {
            "message": "Hello"
        }
        
        response = client.post("/chat", json=payload)
        assert response.status_code == 200

    def test_chat_with_empty_message(self, client):
        """Test that empty message is rejected."""
        payload = {"message": "", "history": []}
        response = client.post("/chat", json=payload)
        
        # Should return 422 for missing required field
        assert response.status_code == 422

    def test_chat_with_model_override(self, client):
        """Test chat accepts model override parameter."""
        payload = {
            "message": "test",
            "history": [],
            "model": "test-model"
        }
        
        response = client.post("/chat", json=payload)
        assert response.status_code == 200

    def test_chat_with_base_url_override(self, client):
        """Test chat accepts base_url override parameter."""
        payload = {
            "message": "test",
            "history": [],
            "base_url": "http://test-llm.example.com/v1"
        }
        
        response = client.post("/chat", json=payload)
        assert response.status_code == 200


class TestRootEndpoint:
    """Tests for root endpoint."""

    def test_root_returns_200(self, client):
        """Test that / returns 200 OK."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert data["status"] == "online"


class TestConfigValidation:
    """Tests for configuration validation."""

    def test_model_parameter_min_length(self, client):
        """Test that model parameter has minimum length of 1."""
        payload = {"model": ""}  # Empty string
        
        response = client.post("/config/model", json=payload)
        
        # Should return 422 for validation error (empty string is too short)
        assert response.status_code == 422

    def test_model_parameter_max_length(self, client):
        """Test that model parameter has maximum length of 256."""
        long_model = "a" * 257
        
        payload = {"model": long_model}
        
        response = client.post("/config/model", json=payload)
        
        # Should return 422 for validation error (too long)
        assert response.status_code == 422

    def test_base_url_parameter_min_length(self, client):
        """Test that base_url parameter has minimum length of 1."""
        payload = {"base_url": ""}
        
        response = client.post("/config/base_url", json=payload)
        
        assert response.status_code == 422

    def test_base_url_parameter_max_length(self, client):
        """Test that base_url parameter has maximum length of 512."""
        long_url = "http://a" * 60  # ~360 chars
        
        payload = {"base_url": long_url}
        
        response = client.post("/config/base_url", json=payload)
        
        assert response.status_code == 422


class TestIntegration:
    """Integration tests for combined functionality."""

    def test_full_workflow(self, client):
        """Test a complete workflow: set config -> give task -> verify."""
        # Step 1: Set configuration
        client.post("/config/model", json={"model": "workflow-test-model"})
        
        # Step 2: Verify model was set
        response = client.get("/config/model")
        assert response.json()["model"] == "workflow-test-model"
        
        # Step 3: Give a task
        payload = {"task": "Integration test", "max_steps": 5}
        response = client.post("/task", json=payload)
        assert response.status_code == 200
        
        # Step 4: Reset configuration
        client.post("/config/model", json={"model": "google/gemma-4-e4b"})

    def test_chat_then_task(self, client):
        """Test chat followed by task."""
        # Chat first
        chat_response = client.post("/chat", json={
            "message": "Hello",
            "history": []
        })
        assert chat_response.status_code == 200
        
        # Then task
        task_response = client.post("/task", json={
            "task": "After chat"
        })
        assert task_response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
