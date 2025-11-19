"""Configuration management for the AI Stock Price Predictor application."""

import json
import os
from pathlib import Path
from typing import Any, Dict


class Config:
    """Configuration manager for application settings."""

    def __init__(self):
        """Initialize configuration manager."""
        self.base_dir = Path(__file__).parent.parent.parent
        self.config_dir = self.base_dir / "config"
        self.default_config_path = self.config_dir / "default_settings.json"
        self.user_config_path = self.config_dir / "user_settings.json"

        self._config: Dict[str, Any] = {}
        self._load_config()

    def _load_config(self) -> None:
        """Load configuration from files."""
        # Load default configuration
        with open(self.default_config_path, 'r') as f:
            self._config = json.load(f)

        # Override with user configuration if exists
        if self.user_config_path.exists():
            with open(self.user_config_path, 'r') as f:
                user_config = json.load(f)
                self._merge_configs(self._config, user_config)

    def _merge_configs(self, base: Dict, override: Dict) -> None:
        """Recursively merge override config into base config."""
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._merge_configs(base[key], value)
            else:
                base[key] = value

    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get configuration value by dot-separated path.

        Args:
            key_path: Dot-separated path (e.g., 'model.lstm_units')
            default: Default value if key not found

        Returns:
            Configuration value or default
        """
        keys = key_path.split('.')
        value = self._config

        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default

        return value

    def set(self, key_path: str, value: Any) -> None:
        """
        Set configuration value by dot-separated path.

        Args:
            key_path: Dot-separated path (e.g., 'model.epochs')
            value: Value to set
        """
        keys = key_path.split('.')
        config = self._config

        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]

        config[keys[-1]] = value

    def save_user_config(self) -> None:
        """Save current configuration to user settings file."""
        self.config_dir.mkdir(exist_ok=True)
        with open(self.user_config_path, 'w') as f:
            json.dump(self._config, f, indent=2)

    @property
    def app_name(self) -> str:
        """Get application name."""
        return self.get('app.name', 'AI Stock Predictor')

    @property
    def app_version(self) -> str:
        """Get application version."""
        return self.get('app.version', '1.0.0')

    @property
    def models_dir(self) -> Path:
        """Get models directory path."""
        path = self.base_dir / "models"
        path.mkdir(exist_ok=True)
        return path

    @property
    def data_dir(self) -> Path:
        """Get data directory path."""
        path = self.base_dir / "data"
        path.mkdir(exist_ok=True)
        return path

    @property
    def logs_dir(self) -> Path:
        """Get logs directory path."""
        path = self.base_dir / "logs"
        path.mkdir(exist_ok=True)
        return path


# Global configuration instance
config = Config()
