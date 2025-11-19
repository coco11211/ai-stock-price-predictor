"""Tests for stock data management."""

import pytest
import numpy as np
import pandas as pd
from src.data.stock_data import StockDataManager


class TestStockDataManager:
    """Test stock data management."""

    @pytest.fixture
    def data_manager(self):
        """Create data manager instance."""
        return StockDataManager()

    def test_initialization(self, data_manager):
        """Test data manager initialization."""
        assert data_manager is not None
        assert data_manager.scaler is not None

    def test_fetch_stock_data(self, data_manager):
        """Test fetching stock data."""
        # Use a well-known stock
        data = data_manager.fetch_stock_data('AAPL', period='5d')

        if data is not None:  # Network dependent
            assert isinstance(data, pd.DataFrame)
            assert len(data) > 0
            assert 'Close' in data.columns

    def test_get_stock_info(self, data_manager):
        """Test getting stock information."""
        info = data_manager.get_stock_info('AAPL')
        assert isinstance(info, dict)
        assert 'symbol' in info
        assert info['symbol'] == 'AAPL'

    def test_prepare_training_data(self, data_manager):
        """Test data preparation for training."""
        # Create sample data
        dates = pd.date_range('2023-01-01', periods=100)
        data = pd.DataFrame({
            'Close': np.random.rand(100) * 100 + 100
        }, index=dates)

        X, y, scaled = data_manager.prepare_data_for_training(
            data,
            sequence_length=10
        )

        assert X.shape[1] == 10  # sequence length
        assert X.shape[2] == 1   # features
        assert len(X) == len(y)
        assert len(scaled) == 100

    def test_calculate_technical_indicators(self, data_manager):
        """Test technical indicators calculation."""
        # Create sample data
        dates = pd.date_range('2023-01-01', periods=100)
        data = pd.DataFrame({
            'Open': np.random.rand(100) * 100 + 100,
            'High': np.random.rand(100) * 100 + 105,
            'Low': np.random.rand(100) * 100 + 95,
            'Close': np.random.rand(100) * 100 + 100,
            'Volume': np.random.randint(1000000, 10000000, 100)
        }, index=dates)

        result = data_manager.calculate_technical_indicators(data)

        assert 'MA_7' in result.columns
        assert 'MA_21' in result.columns
        assert 'RSI' in result.columns
        assert 'MACD' in result.columns

    def test_split_train_test(self, data_manager):
        """Test train/test split."""
        X = np.random.rand(100, 10, 1)
        y = np.random.rand(100)

        X_train, X_test, y_train, y_test = data_manager.split_train_test(
            X, y, train_ratio=0.8
        )

        assert len(X_train) == 80
        assert len(X_test) == 20
        assert len(y_train) == 80
        assert len(y_test) == 20
