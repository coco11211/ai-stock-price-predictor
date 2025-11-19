"""Tests for stock price predictor."""

import pytest
import numpy as np
import pandas as pd
from src.ml.predictor import StockPricePredictor


class TestStockPricePredictor:
    """Test stock price predictor."""

    @pytest.fixture
    def predictor(self):
        """Create predictor instance."""
        return StockPricePredictor()

    def test_initialization(self, predictor):
        """Test predictor initialization."""
        assert predictor is not None
        assert predictor.model is None
        assert predictor.data_manager is not None

    def test_build_model(self, predictor):
        """Test model building."""
        model = predictor.build_model(
            sequence_length=60,
            lstm_units=[64, 32],
            dropout_rate=0.2
        )

        assert model is not None
        assert len(model.layers) > 0
        assert predictor.model is not None

    def test_model_summary(self, predictor):
        """Test getting model summary."""
        # Without model
        summary = predictor.get_model_summary()
        assert "No model" in summary

        # With model
        predictor.build_model()
        summary = predictor.get_model_summary()
        assert len(summary) > 0

    def test_predict_with_no_model(self, predictor):
        """Test prediction without trained model."""
        with pytest.raises(ValueError):
            predictor.predict_future('AAPL', days=30)

    def test_save_model_without_training(self, predictor):
        """Test saving model without training."""
        with pytest.raises(ValueError):
            predictor.save_model('AAPL')
