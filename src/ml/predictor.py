"""LSTM-based stock price prediction model."""

import numpy as np
import pandas as pd
from pathlib import Path
from typing import Optional, Tuple, List
from datetime import datetime, timedelta

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau

from ..utils.logger import logger
from ..utils.config import config
from ..data.stock_data import StockDataManager


class StockPricePredictor:
    """LSTM-based stock price prediction model."""

    def __init__(self):
        """Initialize the predictor."""
        self.model: Optional[Sequential] = None
        self.data_manager = StockDataManager()
        self.history = None
        self.ticker: Optional[str] = None

    def build_model(
        self,
        sequence_length: int = 60,
        lstm_units: List[int] = None,
        dropout_rate: float = 0.2
    ) -> Sequential:
        """
        Build LSTM model architecture.

        Args:
            sequence_length: Number of time steps
            lstm_units: List of units for each LSTM layer
            dropout_rate: Dropout rate for regularization

        Returns:
            Compiled Keras model
        """
        if lstm_units is None:
            lstm_units = config.get('model.lstm_units', [128, 64, 32])

        logger.info(f"Building LSTM model with units: {lstm_units}")

        model = Sequential()

        # First LSTM layer
        model.add(LSTM(
            units=lstm_units[0],
            return_sequences=True,
            input_shape=(sequence_length, 1)
        ))
        model.add(Dropout(dropout_rate))

        # Middle LSTM layers
        for units in lstm_units[1:-1]:
            model.add(LSTM(units=units, return_sequences=True))
            model.add(Dropout(dropout_rate))

        # Last LSTM layer
        model.add(LSTM(units=lstm_units[-1], return_sequences=False))
        model.add(Dropout(dropout_rate))

        # Output layer
        model.add(Dense(units=1))

        # Compile model
        model.compile(
            optimizer='adam',
            loss='mean_squared_error',
            metrics=['mean_absolute_error', 'mean_absolute_percentage_error']
        )

        logger.info("Model built successfully")
        logger.info(f"Total parameters: {model.count_params():,}")

        self.model = model
        return model

    def train(
        self,
        ticker: str,
        period: str = "2y",
        epochs: int = None,
        batch_size: int = None,
        validation_split: float = None
    ) -> dict:
        """
        Train the model on stock data.

        Args:
            ticker: Stock ticker symbol
            period: Data period to fetch
            epochs: Number of training epochs
            batch_size: Batch size for training
            validation_split: Validation data split ratio

        Returns:
            Training history dictionary
        """
        try:
            self.ticker = ticker

            # Get configuration
            if epochs is None:
                epochs = config.get('model.epochs', 50)
            if batch_size is None:
                batch_size = config.get('model.batch_size', 32)
            if validation_split is None:
                validation_split = config.get('model.validation_split', 0.2)

            sequence_length = config.get('model.sequence_length', 60)

            logger.info(f"Starting training for {ticker}")
            logger.info(f"Epochs: {epochs}, Batch size: {batch_size}")

            # Fetch data
            data = self.data_manager.fetch_stock_data(ticker, period=period)
            if data is None:
                raise ValueError(f"Could not fetch data for {ticker}")

            # Prepare data
            X, y, _ = self.data_manager.prepare_data_for_training(
                data,
                sequence_length=sequence_length
            )

            # Build model if not exists
            if self.model is None:
                self.build_model(sequence_length=sequence_length)

            # Callbacks
            callbacks = [
                EarlyStopping(
                    monitor='val_loss',
                    patience=10,
                    restore_best_weights=True,
                    verbose=1
                ),
                ReduceLROnPlateau(
                    monitor='val_loss',
                    factor=0.5,
                    patience=5,
                    min_lr=1e-7,
                    verbose=1
                )
            ]

            # Add model checkpoint
            model_path = config.models_dir / f"{ticker}_best_model.h5"
            callbacks.append(ModelCheckpoint(
                filepath=str(model_path),
                monitor='val_loss',
                save_best_only=True,
                verbose=1
            ))

            # Train model
            logger.info("Training model...")
            self.history = self.model.fit(
                X, y,
                epochs=epochs,
                batch_size=batch_size,
                validation_split=validation_split,
                callbacks=callbacks,
                verbose=1
            )

            # Save final model
            self.save_model(ticker)

            logger.info("Training completed successfully")

            return {
                'loss': self.history.history['loss'],
                'val_loss': self.history.history['val_loss'],
                'mae': self.history.history['mean_absolute_error'],
                'val_mae': self.history.history['val_mean_absolute_error'],
            }

        except Exception as e:
            logger.error(f"Error during training: {str(e)}")
            raise

    def predict_future(
        self,
        ticker: str,
        days: int = 30,
        use_latest_data: bool = True
    ) -> Tuple[np.ndarray, pd.DatetimeIndex]:
        """
        Predict future stock prices.

        Args:
            ticker: Stock ticker symbol
            days: Number of days to predict
            use_latest_data: Whether to fetch latest data

        Returns:
            Tuple of (predictions, dates)
        """
        try:
            if self.model is None:
                raise ValueError("Model not trained or loaded")

            sequence_length = config.get('model.sequence_length', 60)

            # Fetch latest data if needed
            if use_latest_data or self.data_manager.data is None:
                data = self.data_manager.fetch_stock_data(ticker, period="3mo")
                if data is None:
                    raise ValueError(f"Could not fetch data for {ticker}")
            else:
                data = self.data_manager.data

            # Prepare input
            X_input = self.data_manager.prepare_prediction_input(
                data,
                sequence_length=sequence_length
            )

            # Make predictions
            predictions = []
            current_input = X_input.copy()

            logger.info(f"Predicting {days} days into the future...")

            for i in range(days):
                # Predict next value
                pred = self.model.predict(current_input, verbose=0)
                predictions.append(pred[0, 0])

                # Update input for next prediction
                current_input = np.roll(current_input, -1, axis=1)
                current_input[0, -1, 0] = pred[0, 0]

            # Inverse transform predictions
            predictions = np.array(predictions)
            predictions = self.data_manager.inverse_transform_predictions(predictions)

            # Generate future dates
            last_date = data.index[-1]
            future_dates = pd.date_range(
                start=last_date + timedelta(days=1),
                periods=days,
                freq='D'
            )

            logger.info(f"Predictions completed for {days} days")

            return predictions.flatten(), future_dates

        except Exception as e:
            logger.error(f"Error during prediction: {str(e)}")
            raise

    def predict_next_day(self, ticker: str) -> float:
        """
        Predict next day's closing price.

        Args:
            ticker: Stock ticker symbol

        Returns:
            Predicted price
        """
        predictions, _ = self.predict_future(ticker, days=1)
        return float(predictions[0])

    def evaluate_model(
        self,
        ticker: str,
        period: str = "6mo"
    ) -> dict:
        """
        Evaluate model performance on test data.

        Args:
            ticker: Stock ticker symbol
            period: Data period for evaluation

        Returns:
            Dictionary with evaluation metrics
        """
        try:
            if self.model is None:
                raise ValueError("Model not trained or loaded")

            sequence_length = config.get('model.sequence_length', 60)

            # Fetch data
            data = self.data_manager.fetch_stock_data(ticker, period=period)
            if data is None:
                raise ValueError(f"Could not fetch data for {ticker}")

            # Prepare data
            X, y, _ = self.data_manager.prepare_data_for_training(
                data,
                sequence_length=sequence_length
            )

            # Evaluate
            results = self.model.evaluate(X, y, verbose=0)

            metrics = {
                'loss': results[0],
                'mae': results[1],
                'mape': results[2]
            }

            logger.info(f"Evaluation metrics: {metrics}")

            return metrics

        except Exception as e:
            logger.error(f"Error during evaluation: {str(e)}")
            raise

    def save_model(self, ticker: str, filename: Optional[str] = None) -> Path:
        """
        Save trained model to disk.

        Args:
            ticker: Stock ticker symbol
            filename: Optional custom filename

        Returns:
            Path to saved model
        """
        if self.model is None:
            raise ValueError("No model to save")

        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{ticker}_{timestamp}.h5"

        model_path = config.models_dir / filename
        self.model.save(str(model_path))

        logger.info(f"Model saved to {model_path}")
        return model_path

    def load_model(self, model_path: Path) -> None:
        """
        Load trained model from disk.

        Args:
            model_path: Path to model file
        """
        try:
            self.model = load_model(str(model_path))
            logger.info(f"Model loaded from {model_path}")
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            raise

    def get_model_summary(self) -> str:
        """
        Get model architecture summary.

        Returns:
            Model summary string
        """
        if self.model is None:
            return "No model built or loaded"

        from io import StringIO
        stream = StringIO()
        self.model.summary(print_fn=lambda x: stream.write(x + '\n'))
        return stream.getvalue()
