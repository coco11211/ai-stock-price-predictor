"""Logging configuration for the application."""

import logging
import sys
from pathlib import Path
from typing import Optional

from .config import config


class Logger:
    """Logger setup and management."""

    _instance: Optional[logging.Logger] = None

    @classmethod
    def get_logger(cls, name: str = "StockPredictor") -> logging.Logger:
        """
        Get or create logger instance.

        Args:
            name: Logger name

        Returns:
            Configured logger instance
        """
        if cls._instance is None:
            cls._instance = cls._setup_logger(name)
        return cls._instance

    @classmethod
    def _setup_logger(cls, name: str) -> logging.Logger:
        """
        Set up logger with file and console handlers.

        Args:
            name: Logger name

        Returns:
            Configured logger
        """
        logger = logging.getLogger(name)

        # Get log level from config
        log_level = getattr(logging, config.get('logging.level', 'INFO'))
        logger.setLevel(log_level)

        # Remove existing handlers
        logger.handlers.clear()

        # Format
        log_format = config.get(
            'logging.format',
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        formatter = logging.Formatter(log_format)

        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(log_level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        # File handler
        log_file = config.get('logging.file', 'logs/app.log')
        log_path = config.base_dir / log_file
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_path)
        file_handler.setLevel(log_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        return logger


# Global logger instance
logger = Logger.get_logger()
