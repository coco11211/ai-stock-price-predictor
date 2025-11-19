"""Background worker threads for long-running tasks."""

from PyQt6.QtCore import QThread, pyqtSignal
from typing import Optional

from ..ml.predictor import StockPricePredictor
from ..data.stock_data import StockDataManager
from ..utils.logger import logger


class TrainingWorker(QThread):
    """Worker thread for model training."""

    progress = pyqtSignal(str)  # Progress messages
    finished = pyqtSignal(dict)  # Training history
    error = pyqtSignal(str)  # Error messages

    def __init__(
        self,
        predictor: StockPricePredictor,
        ticker: str,
        period: str,
        epochs: int,
        batch_size: int
    ):
        """Initialize training worker."""
        super().__init__()
        self.predictor = predictor
        self.ticker = ticker
        self.period = period
        self.epochs = epochs
        self.batch_size = batch_size

    def run(self):
        """Run training in background thread."""
        try:
            self.progress.emit(f"Starting training for {self.ticker}...")

            history = self.predictor.train(
                ticker=self.ticker,
                period=self.period,
                epochs=self.epochs,
                batch_size=self.batch_size
            )

            self.progress.emit("Training completed successfully!")
            self.finished.emit(history)

        except Exception as e:
            error_msg = f"Training error: {str(e)}"
            logger.error(error_msg)
            self.error.emit(error_msg)


class PredictionWorker(QThread):
    """Worker thread for making predictions."""

    progress = pyqtSignal(str)
    finished = pyqtSignal(object, object)  # predictions, dates
    error = pyqtSignal(str)

    def __init__(
        self,
        predictor: StockPricePredictor,
        ticker: str,
        days: int
    ):
        """Initialize prediction worker."""
        super().__init__()
        self.predictor = predictor
        self.ticker = ticker
        self.days = days

    def run(self):
        """Run prediction in background thread."""
        try:
            self.progress.emit(f"Predicting {self.days} days for {self.ticker}...")

            predictions, dates = self.predictor.predict_future(
                ticker=self.ticker,
                days=self.days,
                use_latest_data=True
            )

            self.progress.emit("Prediction completed!")
            self.finished.emit(predictions, dates)

        except Exception as e:
            error_msg = f"Prediction error: {str(e)}"
            logger.error(error_msg)
            self.error.emit(error_msg)


class DataFetchWorker(QThread):
    """Worker thread for fetching stock data."""

    progress = pyqtSignal(str)
    finished = pyqtSignal(object)  # DataFrame
    error = pyqtSignal(str)

    def __init__(
        self,
        data_manager: StockDataManager,
        ticker: str,
        period: str
    ):
        """Initialize data fetch worker."""
        super().__init__()
        self.data_manager = data_manager
        self.ticker = ticker
        self.period = period

    def run(self):
        """Run data fetching in background thread."""
        try:
            self.progress.emit(f"Fetching data for {self.ticker}...")

            data = self.data_manager.fetch_stock_data(
                ticker=self.ticker,
                period=self.period
            )

            if data is not None:
                # Add technical indicators
                data = self.data_manager.calculate_technical_indicators(data)

            self.progress.emit("Data fetched successfully!")
            self.finished.emit(data)

        except Exception as e:
            error_msg = f"Data fetch error: {str(e)}"
            logger.error(error_msg)
            self.error.emit(error_msg)
