"""AI Stock Price Predictor - Main package."""

__version__ = "1.0.0"
__author__ = "AI Stock Predictor Team"
__description__ = "AI-powered stock price prediction application for Windows"

from .ml.predictor import StockPricePredictor
from .data.stock_data import StockDataManager
from .utils.config import config
from .utils.logger import logger

__all__ = [
    'StockPricePredictor',
    'StockDataManager',
    'config',
    'logger',
]
