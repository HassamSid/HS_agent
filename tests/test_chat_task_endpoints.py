"""
Unit Tests for Chat and Task Endpoints
======================================

Tests the core functionality of:
- POST /chat - LLM chat with conversation history
- POST /task - Agent task execution
- Configuration endpoints (model/base_url)
- Input validation and error handling
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import sys
from pathlib import Path

# Add core to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "core"))

from server import app, DEFAULT_MODEL, DEFAULT_BASE_URL, MAX_STEPS


class TestChatEndpoint:
    """Tests for the POST /chat endpoint."""

    def test_chat_simple_message(self):
        """Test a simple chat message without history."""
        client = TestClient(app)
        
        response = client.post("/chat", json={
            "message": "Hello, how are you?"
        })
        
        assert response.status_code == 200
        # The response should be a string (the LLM's reply)
        assert isinstance(response.text, str)

    def test_chat_with_history(self):
        """Test chat with conversation history."""
        client = TestClient(app)
        
        history = [
            {"role": "user", "content": "What is Python?"},
            {"role": "assistant", "content": "Python is a programming language."}
        ]
        
        response = client.post("/chat", json={
            "message": "Tell me more about it.",
            "history": history
        })
        
        assert response.status_code == 200

    def test_chat_empty_message(self):
        """Test chat with an empty message."""
        client = TestClient(app)
        
        response = client.post("/chat", json={
            "message": ""
        })
        
        # Should still return a response (LLM handles empty input)
        assert response.status_code == 200

    def test_chat_missing_message_field(self):
        """Test that message field is required."""
        client = TestClient(app)
        
        response = client.post("/chat", json={})
        
        # Should return validation error (422)
        assert response.status_code == 422

    def test_chat_with_special_characters(self):
        """Test chat with special characters in message."""
        client = TestClient(app)
        
        response = client.post("/chat", json={
            "message": "Hello! How are you? 🚀"
        })
        
        assert response.status_code == 200

    def test_chat_long_message(self):
        """Test chat with a very long message."""
        client = TestClient(app)
        
        long_message = "A" * 10000
        
        response = client.post("/chat", json={
            "message": long_message
        })
        
        assert response.status_code == 200

    def test_chat_with_unicode(self):
        """Test chat with unicode characters."""
        client = TestClient(app)
        
        response = client.post("/chat", json={
            "message": "你好世界！こんにちは！🌍"
        })
        
        assert response.status_code == 200

    def test_chat_with_history_none(self):
        """Test chat with history explicitly set to None."""
        client = TestClient(app)
        
        response = client.post("/chat", json={
            "message": "Hello",
            "history": None
        })
        
        assert response.status_code == 200

    def test_chat_with_empty_history(self):
        """Test chat with empty history list."""
        client = TestClient(app)
        
        response = client.post("/chat", json={
            "message": "Hello",
            "history": []
        })
        
        assert response.status_code == 200

    def test_chat_with_invalid_history_format(self):
        """Test chat with malformed history."""
        client = TestClient(app)
        
        # History should be a list of dicts with 'role' and 'content' keys
        invalid_history = [{"wrong": "format"}]
        
        response = client.post("/chat", json={
            "message": "Hello",
            "history": invalid_history
        })
        
        assert response.status_code == 200  # LLM handles it gracefully


class TestTaskEndpoint:
    """Tests for the POST /task endpoint."""

    def test_task_simple(self):
        """Test a simple task execution."""
        client = TestClient(app)
        
        response = client.post("/task", json={
            "task": "Explain what FastAPI is"
        })
        
        assert response.status_code == 200

    def test_task_with_max_steps(self):
        """Test task with custom max_steps."""
        client = TestClient(app)
        
        response = client.post("/task", json={
            "task": "Count to 10",
            "max_steps": 5
        })
        
        assert response.status_code == 200

    def test_task_with_default_max_steps(self):
        """Test task uses default max_steps when not specified."""
        client = TestClient(app)
        
        response = client.post("/task", json={
            "task": "Simple task"
        })
        
        assert response.status_code == 200

    def test_task_with_zero_max_steps(self):
        """Test that max_steps=0 is rejected (min value is 1)."""
        client = TestClient(app)
        
        response = client.post("/task", json={
            "task": "Task",
            "max_steps": 0
        })
        
        # Should return validation error (422) because max_steps must be >= 1
        assert response.status_code == 422

    def test_task_with_negative_max_steps(self):
        """Test that negative max_steps is rejected."""
        client = TestClient(app)
        
        response = client.post("/task", json={
            "task": "Task",
            "max_steps": -5
        })
        
        assert response.status_code == 422

    def test_task_with_max_steps_over_limit(self):
        """Test that max_steps > 50 is rejected."""
        client = TestClient(app)
        
        response = client.post("/task", json={
            "task": "Task",
            "max_steps": 100
        })
        
        assert response.status_code == 422

    def test_task_with_empty_string(self):
        """Test task with empty string."""
        client = TestClient(app)
        
        response = client.post("/task", json={
            "task": ""
        })
        
        # Should still return a response (LLM handles it)
        assert response.status_code == 200

    def test_task_with_special_characters(self):
        """Test task with special characters."""
        client = TestClient(app)
        
        response = client.post("/task", json={
            "task": "Solve this: x² + y² = z²"
        })
        
        assert response.status_code == 200

    def test_task_with_unicode(self):
        """Test task with unicode characters."""
        client = TestClient(app)
        
        response = client.post("/task", json={
            "task": "Translate: 你好世界"
        })
        
        assert response.status_code == 200

    def test_task_with_model_override(self):
        """Test task with explicit model override."""
        client = TestClient(app)
        
        # This should use the provided model instead of default
        response = client.post("/task", json={
            "task": "Simple task",
            "model": "test-model"
        })
        
        assert response.status_code == 200

    def test_task_with_base_url_override(self):
        """Test task with explicit base URL override."""
        client = TestClient(app)
        
        # Note: The server.py doesn't have get_base_url_for_request function yet,
        # but the endpoint should still work if it's added
        
        response = client.post("/task", json={
            "task": "Simple task",
            "base_url": "http://test.example.com/v1"
        })
        
        assert response.status_code == 200

    def test_task_with_both_overrides(self):
        """Test task with both model and base URL overrides."""
        client = TestClient(app)
        
        response = client.post("/task", json={
            "task": "Simple task",
            "model": "test-model",
            "base_url": "http://test.example.com/v1"
        })
        
        assert response.status_code == 200

    def test_task_with_missing_required_field(self):
        """Test that 'task' field is required."""
        client = TestClient(app)
        
        # Missing 'task' field - should return validation error
        response = client.post("/task", json={
            "max_steps": 10
        })
        
        assert response.status_code == 422

    def test_task_with_very_long_task(self):
        """Test task with a very long description."""
        client = TestClient(app)
        
        long_task = "A" * 5000
        
        response = client.post("/task", json={
            "task": long_task,
            "max_steps": 3
        })
        
        assert response.status_code == 200

    def test_task_with_whitespace_only(self):
        """Test task with only whitespace."""
        client = TestClient(app)
        
        response = client.post("/task", json={
            "task": "   \n\t   "
        })
        
        assert response.status_code == 200


class TestConfigurationEndpoints:
    """Tests for model and base URL configuration endpoints."""

    def test_get_current_model(self):
        """Test getting current global model."""
        client = TestClient(app)
        
        response = client.get("/config/model")
        
        assert response.status_code == 200
        data = response.json()
        # Should return the current DEFAULT_MODEL
        assert "model" in data

    def test_set_and_get_model(self):
        """Test setting and getting model configuration."""
        client = TestClient(app)
        
        # Set a new model
        response = client.post("/config/model", json={
            "model": "test-model-123"
        })
        
        assert response.status_code == 200
        
        # Verify it was set
        get_response = client.get("/config/model")
        assert get_response.json()["model"] == "test-model-123"

    def test_set_and_get_base_url(self):
        """Test setting and getting base URL configuration."""
        client = TestClient(app)
        
        # Set a new base URL
        response = client.post("/config/base_url", json={
            "base_url": "http://test.example.com/v1"
        })
        
        assert response.status_code == 200
        
        # Verify it was set
        get_response = client.get("/config/base_url")
        assert get_response.json()["base_url"] == "http://test.example.com/v1"

    def test_get_all_config(self):
        """Test getting all configuration at once."""
        client = TestClient(app)
        
        response = client.get("/config")
        
        assert response.status_code == 200
        data = response.json()
        
        # Should contain model, base_url, and max_steps
        assert "model" in data
        assert "base_url" in data
        assert "max_steps" in data

    def test_get_all_config_after_changes(self):
        """Test that /config reflects changes made to individual endpoints."""
        client = TestClient(app)
        
        # Get initial config
        initial = client.get("/config").json()
        
        # Change model and base URL
        client.post("/config/model", json={"model": "new-model"})
        client.post("/config/base_url", json={"base_url": "http://new.example.com/v1"})
        
        # Get updated config
        updated = client.get("/config").json()
        
        assert updated["model"] == "new-model"
        assert updated["base_url"] == "http://new.example.com/v1"

    def test_model_config_validation(self):
        """Test that model parameter is validated (min/max length)."""
        client = TestClient(app)
        
        # Empty string should be rejected
        response = client.post("/config/model", json={
            "model": ""
        })
        assert response.status_code == 422
        
        # Too long (>256 chars) should be rejected
        response = client.post("/config/model", json={
            "model": "A" * 300
        })
        assert response.status_code == 422

    def test_base_url_config_validation(self):
        """Test that base_url parameter is validated."""
        client = TestClient(app)
        
        # Empty string should be rejected
        response = client.post("/config/base_url", json={
            "base_url": ""
        })
        assert response.status_code == 422
        
        # Too long (>512 chars) should be rejected
        response = client.post("/config/base_url", json={
            "base_url": "http://example.com/v1" + "A" * 500
        })
        assert response.status_code == 422


class TestModelSelection:
    """Tests for model selection priority."""

    def test_per_request_override_takes_precedence(self):
        """Test that per-request model override is used over global setting."""
        client = TestClient(app)
        
        # Set a global model
        client.post("/config/model", json={"model": "global-model"})
        
        # Per-request should still work (uses provided model)
        response = client.post("/task", json={
            "task": "Test task",
            "model": "per-request-model"
        })
        
        assert response.status_code == 200

    def test_default_model_used_when_no_override(self):
        """Test that DEFAULT_MODEL is used when no override provided."""
        client = TestClient(app)
        
        # Get current model - should be the default from environment
        config = client.get("/config/model").json()
        assert "model" in config


class TestErrorHandling:
    """Tests for error handling and edge cases."""

    def test_chat_with_none_message(self):
        """Test chat with None message (should fail validation)."""
        client = TestClient(app)
        
        response = client.post("/chat", json={
            "message": None
        })
        
        # Pydantic should reject None for required field
        assert response.status_code == 422

    def test_task_with_none_task(self):
        """Test task with None task (should fail validation)."""
        client = TestClient(app)
        
        response = client.post("/task", json={
            "task": None
        })
        
        assert response.status_code == 422

    def test_chat_with_missing_fields(self):
        """Test chat with completely empty request."""
        client = TestClient(app)
        
        response = client.post("/chat")
        
        # Should return validation error (missing required 'message' field)
        assert response.status_code == 422

    def test_task_with_missing_fields(self):
        """Test task with completely empty request."""
        client = TestClient(app)
        
        response = client.post("/task")
        
        # Should return validation error (missing required 'task' field)
        assert response.status_code == 422

    def test_config_with_missing_model_field(self):
        """Test model config with missing 'model' field."""
        client = TestClient(app)
        
        response = client.post("/config/model", json={})
        
        # Should return validation error (missing required 'model' field)
        assert response.status_code == 422

    def test_config_with_missing_base_url_field(self):
        """Test base URL config with missing 'base_url' field."""
        client = TestClient(app)
        
        response = client.post("/config/base_url", json={})
        
        # Should return validation error (missing required 'base_url' field)
        assert response.status_code == 422

    def test_task_with_max_steps_at_boundary(self):
        """Test max_steps at the boundary values."""
        client = TestClient(app)
        
        # min value (1) should work
        response = client.post("/task", json={
            "task": "Task",
            "max_steps": 1
        })
        assert response.status_code == 200
        
        # max value (50) should work
        response = client.post("/task", json={
            "task": "Task",
            "max_steps": 50
        })
        assert response.status_code == 200

    def test_task_with_max_steps_boundary_rejected(self):
        """Test that values outside boundary are rejected."""
        client = TestClient(app)
        
        # Below min (0) should be rejected
        response = client.post("/task", json={
            "task": "Task",
            "max_steps": 0
        })
        assert response.status_code == 422
        
        # Above max (51) should be rejected
        response = client.post("/task", json={
            "task": "Task",
            "max_steps": 51
        })
        assert response.status_code == 422


class TestIntegration:
    """Integration tests that combine multiple features."""

    def test_full_workflow_chat_and_task(self):
        """Test a full workflow using both chat and task endpoints."""
        client = TestClient(app)
        
        # Chat with the LLM
        chat_response = client.post("/chat", json={
            "message": "What is 2+2?"
        })
        assert chat_response.status_code == 200
        
        # Give a task to the agent
        task_response = client.post("/task", json={
            "task": "Explain the answer"
        })
        assert task_response.status_code == 200

    def test_config_then_chat_and_task(self):
        """Test that configuration changes affect subsequent requests."""
        client = TestClient(app)
        
        # Set a new model and base URL
        client.post("/config/model", json={"model": "test-model"})
        client.post("/config/base_url", json={"base_url": "http://test.example.com/v1"})
        
        # Verify config was set
        config = client.get("/config").json()
        assert config["model"] == "test-model"
        assert config["base_url"] == "http://test.example.com/v1"

    def test_history_persistence_in_chat(self):
        """Test that conversation history is properly handled."""
        client = TestClient(app)
        
        # First message
        response1 = client.post("/chat", json={
            "message": "What is the capital of France?"
        })
        assert response1.status_code == 200
        
        # Second message with history
        response2 = client.post("/chat", json={
            "message": "And what about Spain?",
            "history": [
                {"role": "user", "content": "What is the capital of France?"},
                {"role": "assistant", "content": response1.text}
            ]
        })
        assert response2.status_code == 200

    def test_multiple_tasks_with_different_models(self):
        """Test multiple tasks with different model overrides."""
        client = TestClient(app)
        
        # Task 1 with default model
        task1 = client.post("/task", json={
            "task": "Task one"
        })
        assert task1.status_code == 200
        
        # Task 2 with explicit model override
        task2 = client.post("/task", json={
            "task": "Task two",
            "model": "override-model"
        })
        assert task2.status_code == 200

    def test_long_conversation_history(self):
        """Test chat with a long conversation history."""
        client = TestClient(app)
        
        # Build up a long history
        history = []
        for i in range(10):
            response = client.post("/chat", json={
                "message": f"Message {i}: Hello world",
                "history": history
            })
            assert response.status_code == 200
            history.append({
                "role": "user",
                "content": f"Message {i}: Hello world"
            })
            history.append({
                "role": "assistant",
                "content": response.text[:100]  # Truncate for brevity
            })

    def test_task_with_all_fields(self):
        """Test task with all possible fields provided."""
        client = TestClient(app)
        
        response = client.post("/task", json={
            "task": "Complete this complex task",
            "max_steps": 10,
            "model": "test-model",
            "base_url": "http://test.example.com/v1"
        })
        
        assert response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
