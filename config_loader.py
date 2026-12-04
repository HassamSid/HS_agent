"""Configuration loader for PersonalAgent server.

This module provides easy ways to load configuration from files,
including model selection settings.
"""

import json
import os
from pathlib import Path


def load_config_from_file(config_path: str = "config.json") -> dict:
    """Load configuration from a JSON file.
    
    Args:
        config_path: Path to the config file (default: config.json)
        
    Returns:
        Dictionary with loaded configuration
        
    Example config.json:
    {
        "model": "google/gemma-4-e4b",
        "base_url": "http://localhost:1234/v1",
        "max_steps": 15,
        "tavily_api_key": "tvly-dev-your-key"
    }
    """
    config_path = Path(config_path)
    
    if not config_path.exists():
        print(f"⚠️ Config file '{config_path}' not found. Using defaults.")
        return {}
    
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        # Apply configuration to environment variables
        if "model" in config:
            os.environ["MODEL"] = str(config["model"])
            print(f"✅ Set MODEL={config['model']}")
            
        if "base_url" in config:
            os.environ["LLM_BASE_URL"] = str(config["base_url"])
            print(f"✅ Set LLM_BASE_URL={config['base_url']}")
            
        if "max_steps" in config:
            # Note: This would need to be updated in Agent.py as well
            pass
            
        return config
        
    except json.JSONDecodeError as e:
        print(f"❌ Error parsing config file: {e}")
        return {}


def save_config_to_file(config_path: str = "config.json", **kwargs) -> bool:
    """Save configuration to a JSON file.
    
    Args:
        config_path: Path to the config file
        **kwargs: Configuration key-value pairs
        
    Returns:
        True if successful, False otherwise
    """
    try:
        with open(config_path, 'w') as f:
            json.dump(kwargs, f, indent=2)
        print(f"✅ Saved configuration to {config_path}")
        return True
    except IOError as e:
        print(f"❌ Error saving config file: {e}")
        return False


def get_default_config() -> dict:
    """Return default configuration values."""
    return {
        "model": os.environ.get("MODEL", "google/gemma-4-e4b"),
        "base_url": os.environ.get("LLM_BASE_URL", "http://26.115.78.248:1234/v1"),
        "max_steps": 15,
    }


if __name__ == "__main__":
    # Example usage
    print("Loading default config...")
    config = get_default_config()
    print(f"Current model: {config['model']}")
    
    # Save a new configuration
    save_config_to_file(
        "my_config.json",
        model="llama-3.1:8b",
        base_url="http://localhost:1234/v1"
    )
