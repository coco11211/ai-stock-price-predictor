"""Stock data fetching and preprocessing module."""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Optional, Tuple, List
from sklearn.preprocessing import MinMaxScaler

from ..utils.logger import logger
from ..utils.config import config


class StockDataManager:
    """Manages stock data fetching and preprocessing."""

    def __init__(self):
        """Initialize stock data manager."""
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        self.data: Optional[pd.DataFrame] = None
        self.ticker: Optional[str] = None

    def fetch_stock_data(
        self,
        ticker: str,
        period: str = "2y",
        interval: str = "1d"
    ) -> Optional[pd.DataFrame]:
        """
        Fetch stock data from Yahoo Finance.

        Args:
            ticker: Stock ticker symbol
            period: Data period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            interval: Data interval (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)

        Returns:
            DataFrame with stock data or None if failed
        """
        try:
            logger.info(f"Fetching stock data for {ticker} (period={period}, interval={interval})")

            stock = yf.Ticker(ticker)
            df = stock.history(period=period, interval=interval)

            if df.empty:
                logger.error(f"No data found for ticker: {ticker}")
                return None

            # Store data
            self.data = df
            self.ticker = ticker

            logger.info(f"Successfully fetched {len(df)} records for {ticker}")
            return df

        except Exception as e:
            logger.error(f"Error fetching stock data for {ticker}: {str(e)}")
            return None

    def get_stock_info(self, ticker: str) -> dict:
        """
        Get stock information and metadata.

        Args:
            ticker: Stock ticker symbol

        Returns:
            Dictionary with stock information
        """
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            return {
                'name': info.get('longName', ticker),
                'symbol': ticker,
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'market_cap': info.get('marketCap', 0),
                'current_price': info.get('currentPrice', 0),
                'previous_close': info.get('previousClose', 0),
                'volume': info.get('volume', 0),
            }
        except Exception as e:
            logger.error(f"Error fetching stock info for {ticker}: {str(e)}")
            return {'name': ticker, 'symbol': ticker}

    def prepare_data_for_training(
        self,
        data: pd.DataFrame,
        target_column: str = 'Close',
        sequence_length: int = 60
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Prepare data for LSTM training.

        Args:
            data: Stock data DataFrame
            target_column: Column to predict
            sequence_length: Number of time steps to use for prediction

        Returns:
            Tuple of (X_train, y_train, scaled_data)
        """
        try:
            # Extract target column
            dataset = data[[target_column]].values

            # Scale data
            scaled_data = self.scaler.fit_transform(dataset)

            # Create sequences
            X, y = [], []
            for i in range(sequence_length, len(scaled_data)):
                X.append(scaled_data[i - sequence_length:i, 0])
                y.append(scaled_data[i, 0])

            X, y = np.array(X), np.array(y)

            # Reshape for LSTM [samples, time steps, features]
            X = np.reshape(X, (X.shape[0], X.shape[1], 1))

            logger.info(f"Prepared training data: X shape={X.shape}, y shape={y.shape}")
            return X, y, scaled_data

        except Exception as e:
            logger.error(f"Error preparing training data: {str(e)}")
            raise

    def prepare_prediction_input(
        self,
        data: pd.DataFrame,
        target_column: str = 'Close',
        sequence_length: int = 60
    ) -> np.ndarray:
        """
        Prepare input data for prediction.

        Args:
            data: Recent stock data
            target_column: Column to use
            sequence_length: Number of time steps

        Returns:
            Prepared input array
        """
        try:
            # Get last sequence_length values
            recent_data = data[[target_column]].tail(sequence_length).values

            # Scale data
            scaled_data = self.scaler.transform(recent_data)

            # Reshape for LSTM
            X = np.reshape(scaled_data, (1, sequence_length, 1))

            return X

        except Exception as e:
            logger.error(f"Error preparing prediction input: {str(e)}")
            raise

    def inverse_transform_predictions(self, predictions: np.ndarray) -> np.ndarray:
        """
        Inverse transform scaled predictions to original scale.

        Args:
            predictions: Scaled predictions

        Returns:
            Predictions in original scale
        """
        return self.scaler.inverse_transform(predictions.reshape(-1, 1))

    def calculate_technical_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate technical indicators for stock data.

        Args:
            data: Stock data DataFrame

        Returns:
            DataFrame with added technical indicators
        """
        df = data.copy()

        # Moving Averages
        df['MA_7'] = df['Close'].rolling(window=7).mean()
        df['MA_21'] = df['Close'].rolling(window=21).mean()
        df['MA_50'] = df['Close'].rolling(window=50).mean()

        # Exponential Moving Averages
        df['EMA_12'] = df['Close'].ewm(span=12, adjust=False).mean()
        df['EMA_26'] = df['Close'].ewm(span=26, adjust=False).mean()

        # MACD
        df['MACD'] = df['EMA_12'] - df['EMA_26']
        df['Signal_Line'] = df['MACD'].ewm(span=9, adjust=False).mean()

        # RSI
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))

        # Bollinger Bands
        df['BB_Middle'] = df['Close'].rolling(window=20).mean()
        bb_std = df['Close'].rolling(window=20).std()
        df['BB_Upper'] = df['BB_Middle'] + (bb_std * 2)
        df['BB_Lower'] = df['BB_Middle'] - (bb_std * 2)

        # Daily Returns
        df['Daily_Return'] = df['Close'].pct_change()

        # Volatility
        df['Volatility'] = df['Daily_Return'].rolling(window=21).std()

        return df

    def split_train_test(
        self,
        X: np.ndarray,
        y: np.ndarray,
        train_ratio: float = 0.8
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Split data into training and testing sets.

        Args:
            X: Input features
            y: Target values
            train_ratio: Ratio of training data

        Returns:
            Tuple of (X_train, X_test, y_train, y_test)
        """
        split_idx = int(len(X) * train_ratio)

        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]

        logger.info(
            f"Split data - Train: {len(X_train)} samples, Test: {len(X_test)} samples"
        )

        return X_train, X_test, y_train, y_test
