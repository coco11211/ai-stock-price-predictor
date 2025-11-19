"""Tests for configuration management."""

import pytest
from pathlib import Path
from src.utils.config import Config


class TestConfig:
    """Test configuration management."""

    def test_config_initialization(self):
        """Test config initialization."""
        config = Config()
        assert config is not None
        assert config._config is not None

    def test_get_config_value(self):
        """Test getting configuration values."""
        config = Config()
        app_name = config.get('app.name')
        assert app_name is not None
        assert isinstance(app_name, str)

    def test_get_nested_config(self):
        """Test getting nested configuration."""
        config = Config()
        lstm_units = config.get('model.lstm_units')
        assert lstm_units is not None
        assert isinstance(lstm_units, list)

    def test_get_default_value(self):
        """Test getting default value for missing key."""
        config = Config()
        value = config.get('nonexistent.key', 'default')
        assert value == 'default'

    def test_set_config_value(self):
        """Test setting configuration values."""
        config = Config()
        config.set('test.key', 'test_value')
        assert config.get('test.key') == 'test_value'

    def test_app_properties(self):
        """Test application properties."""
        config = Config()
        assert isinstance(config.app_name, str)
        assert isinstance(config.app_version, str)

    def test_directory_properties(self):
        """Test directory properties."""
        config = Config()
        assert isinstance(config.models_dir, Path)
        assert isinstance(config.data_dir, Path)
        assert isinstance(config.logs_dir, Path)
