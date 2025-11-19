"""Main application window."""

import sys
from pathlib import Path
from typing import Optional

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QPushButton, QLineEdit, QLabel, QGroupBox, QSpinBox, QComboBox,
    QProgressBar, QTextEdit, QMessageBox, QFileDialog, QTabWidget
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QIcon

from .chart_widget import StockChartWidget
from .workers import TrainingWorker, PredictionWorker, DataFetchWorker
from .styles import get_theme_stylesheet
from ..ml.predictor import StockPricePredictor
from ..data.stock_data import StockDataManager
from ..utils.logger import logger
from ..utils.config import config


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        """Initialize main window."""
        super().__init__()

        # Initialize components
        self.predictor = StockPricePredictor()
        self.data_manager = StockDataManager()

        # Worker threads
        self.training_worker: Optional[TrainingWorker] = None
        self.prediction_worker: Optional[PredictionWorker] = None
        self.data_fetch_worker: Optional[DataFetchWorker] = None

        # Current state
        self.current_ticker: Optional[str] = None
        self.model_trained = False

        self.init_ui()
        self.apply_stylesheet()

    def init_ui(self):
        """Initialize user interface."""
        # Window settings
        self.setWindowTitle(f"{config.app_name} v{config.app_version}")
        self.setGeometry(100, 100, 1400, 900)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QHBoxLayout(central_widget)

        # Left panel (controls)
        left_panel = self.create_left_panel()
        main_layout.addWidget(left_panel, stretch=1)

        # Right panel (chart and results)
        right_panel = self.create_right_panel()
        main_layout.addWidget(right_panel, stretch=3)

        # Status bar
        self.statusBar().showMessage("Ready")

        logger.info("Main window initialized")

    def create_left_panel(self) -> QWidget:
        """Create left control panel."""
        panel = QWidget()
        layout = QVBoxLayout(panel)

        # Title
        title_label = QLabel("AI Stock Price Predictor")
        title_label.setObjectName("title")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        # Stock Input Section
        stock_group = self.create_stock_input_group()
        layout.addWidget(stock_group)

        # Training Section
        training_group = self.create_training_group()
        layout.addWidget(training_group)

        # Prediction Section
        prediction_group = self.create_prediction_group()
        layout.addWidget(prediction_group)

        # Model Management Section
        model_group = self.create_model_group()
        layout.addWidget(model_group)

        # Progress section
        progress_group = self.create_progress_group()
        layout.addWidget(progress_group)

        layout.addStretch()

        return panel

    def create_stock_input_group(self) -> QGroupBox:
        """Create stock input group."""
        group = QGroupBox("Stock Selection")
        layout = QVBoxLayout(group)

        # Ticker input
        ticker_layout = QHBoxLayout()
        ticker_layout.addWidget(QLabel("Ticker:"))
        self.ticker_input = QLineEdit()
        self.ticker_input.setPlaceholderText("e.g., AAPL, GOOGL, MSFT")
        self.ticker_input.setText("AAPL")
        ticker_layout.addWidget(self.ticker_input)
        layout.addLayout(ticker_layout)

        # Period selection
        period_layout = QHBoxLayout()
        period_layout.addWidget(QLabel("Period:"))
        self.period_combo = QComboBox()
        self.period_combo.addItems(["1mo", "3mo", "6mo", "1y", "2y", "5y", "max"])
        self.period_combo.setCurrentText("2y")
        period_layout.addWidget(self.period_combo)
        layout.addLayout(period_layout)

        # Fetch data button
        self.fetch_button = QPushButton("Fetch Stock Data")
        self.fetch_button.setObjectName("primary")
        self.fetch_button.clicked.connect(self.fetch_stock_data)
        layout.addWidget(self.fetch_button)

        return group

    def create_training_group(self) -> QGroupBox:
        """Create training controls group."""
        group = QGroupBox("Model Training")
        layout = QGridLayout(group)

        # Epochs
        layout.addWidget(QLabel("Epochs:"), 0, 0)
        self.epochs_spin = QSpinBox()
        self.epochs_spin.setRange(10, 200)
        self.epochs_spin.setValue(config.get('model.epochs', 50))
        layout.addWidget(self.epochs_spin, 0, 1)

        # Batch size
        layout.addWidget(QLabel("Batch Size:"), 1, 0)
        self.batch_spin = QSpinBox()
        self.batch_spin.setRange(8, 128)
        self.batch_spin.setValue(config.get('model.batch_size', 32))
        layout.addWidget(self.batch_spin, 1, 1)

        # Sequence length
        layout.addWidget(QLabel("Sequence:"), 2, 0)
        self.sequence_spin = QSpinBox()
        self.sequence_spin.setRange(30, 120)
        self.sequence_spin.setValue(config.get('model.sequence_length', 60))
        layout.addWidget(self.sequence_spin, 2, 1)

        # Train button
        self.train_button = QPushButton("Train Model")
        self.train_button.setObjectName("success")
        self.train_button.clicked.connect(self.train_model)
        self.train_button.setEnabled(False)
        layout.addWidget(self.train_button, 3, 0, 1, 2)

        return group

    def create_prediction_group(self) -> QGroupBox:
        """Create prediction controls group."""
        group = QGroupBox("Prediction")
        layout = QVBoxLayout(group)

        # Prediction days
        days_layout = QHBoxLayout()
        days_layout.addWidget(QLabel("Days Ahead:"))
        self.prediction_days_spin = QSpinBox()
        self.prediction_days_spin.setRange(1, 365)
        self.prediction_days_spin.setValue(30)
        days_layout.addWidget(self.prediction_days_spin)
        layout.addLayout(days_layout)

        # Predict button
        self.predict_button = QPushButton("Make Prediction")
        self.predict_button.setObjectName("primary")
        self.predict_button.clicked.connect(self.make_prediction)
        self.predict_button.setEnabled(False)
        layout.addWidget(self.predict_button)

        return group

    def create_model_group(self) -> QGroupBox:
        """Create model management group."""
        group = QGroupBox("Model Management")
        layout = QVBoxLayout(group)

        # Save model button
        self.save_button = QPushButton("Save Model")
        self.save_button.clicked.connect(self.save_model)
        self.save_button.setEnabled(False)
        layout.addWidget(self.save_button)

        # Load model button
        self.load_button = QPushButton("Load Model")
        self.load_button.clicked.connect(self.load_model)
        layout.addWidget(self.load_button)

        return group

    def create_progress_group(self) -> QGroupBox:
        """Create progress indicator group."""
        group = QGroupBox("Status")
        layout = QVBoxLayout(group)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)  # Indeterminate
        self.progress_bar.hide()
        layout.addWidget(self.progress_bar)

        # Status text
        self.status_text = QTextEdit()
        self.status_text.setReadOnly(True)
        self.status_text.setMaximumHeight(150)
        layout.addWidget(self.status_text)

        return group

    def create_right_panel(self) -> QWidget:
        """Create right panel with chart and results."""
        panel = QWidget()
        layout = QVBoxLayout(panel)

        # Tabs
        tabs = QTabWidget()

        # Chart tab
        chart_tab = QWidget()
        chart_layout = QVBoxLayout(chart_tab)
        self.chart_widget = StockChartWidget()
        chart_layout.addWidget(self.chart_widget)
        tabs.addTab(chart_tab, "Price Chart")

        # Statistics tab
        stats_tab = QWidget()
        stats_layout = QVBoxLayout(stats_tab)
        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        stats_layout.addWidget(self.stats_text)
        tabs.addTab(stats_tab, "Statistics & Analysis")

        # Model info tab
        model_tab = QWidget()
        model_layout = QVBoxLayout(model_tab)
        self.model_info_text = QTextEdit()
        self.model_info_text.setReadOnly(True)
        model_layout.addWidget(self.model_info_text)
        tabs.addTab(model_tab, "Model Information")

        layout.addWidget(tabs)

        return panel

    def apply_stylesheet(self):
        """Apply dark theme stylesheet."""
        self.setStyleSheet(get_theme_stylesheet())

    def log_message(self, message: str):
        """Add message to status log."""
        self.status_text.append(f"[{self.get_timestamp()}] {message}")
        logger.info(message)

    def get_timestamp(self) -> str:
        """Get current timestamp string."""
        from datetime import datetime
        return datetime.now().strftime("%H:%M:%S")

    def fetch_stock_data(self):
        """Fetch stock data in background thread."""
        ticker = self.ticker_input.text().strip().upper()
        if not ticker:
            QMessageBox.warning(self, "Input Error", "Please enter a stock ticker.")
            return

        period = self.period_combo.currentText()

        self.current_ticker = ticker
        self.log_message(f"Fetching data for {ticker}...")

        # Disable controls
        self.fetch_button.setEnabled(False)
        self.progress_bar.show()

        # Create and start worker
        self.data_fetch_worker = DataFetchWorker(self.data_manager, ticker, period)
        self.data_fetch_worker.progress.connect(self.log_message)
        self.data_fetch_worker.finished.connect(self.on_data_fetched)
        self.data_fetch_worker.error.connect(self.on_fetch_error)
        self.data_fetch_worker.start()

    def on_data_fetched(self, data):
        """Handle fetched data."""
        self.progress_bar.hide()
        self.fetch_button.setEnabled(True)

        if data is not None and not data.empty:
            # Plot data
            self.chart_widget.plot_historical_data(data, self.current_ticker)

            # Update statistics
            self.update_statistics(data)

            # Enable training
            self.train_button.setEnabled(True)

            self.log_message(f"Data loaded: {len(data)} records")
            self.statusBar().showMessage(f"Data loaded for {self.current_ticker}")
        else:
            QMessageBox.warning(
                self,
                "Data Error",
                f"Could not fetch data for {self.current_ticker}"
            )

    def on_fetch_error(self, error_msg: str):
        """Handle fetch error."""
        self.progress_bar.hide()
        self.fetch_button.setEnabled(True)
        QMessageBox.critical(self, "Fetch Error", error_msg)

    def train_model(self):
        """Train model in background thread."""
        if not self.current_ticker:
            QMessageBox.warning(self, "Error", "Please fetch stock data first.")
            return

        reply = QMessageBox.question(
            self,
            "Confirm Training",
            f"Train model for {self.current_ticker}?\nThis may take several minutes.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        # Get parameters
        epochs = self.epochs_spin.value()
        batch_size = self.batch_spin.value()
        period = self.period_combo.currentText()

        # Update config
        config.set('model.sequence_length', self.sequence_spin.value())

        self.log_message(f"Starting training (epochs={epochs}, batch={batch_size})...")

        # Disable controls
        self.train_button.setEnabled(False)
        self.progress_bar.show()

        # Create and start worker
        self.training_worker = TrainingWorker(
            self.predictor,
            self.current_ticker,
            period,
            epochs,
            batch_size
        )
        self.training_worker.progress.connect(self.log_message)
        self.training_worker.finished.connect(self.on_training_finished)
        self.training_worker.error.connect(self.on_training_error)
        self.training_worker.start()

    def on_training_finished(self, history: dict):
        """Handle training completion."""
        self.progress_bar.hide()
        self.train_button.setEnabled(True)
        self.model_trained = True

        # Enable prediction and save
        self.predict_button.setEnabled(True)
        self.save_button.setEnabled(True)

        # Update model info
        self.update_model_info(history)

        self.log_message("Training completed successfully!")
        self.statusBar().showMessage("Model trained successfully")

        QMessageBox.information(
            self,
            "Training Complete",
            f"Model training completed for {self.current_ticker}!"
        )

    def on_training_error(self, error_msg: str):
        """Handle training error."""
        self.progress_bar.hide()
        self.train_button.setEnabled(True)
        QMessageBox.critical(self, "Training Error", error_msg)

    def make_prediction(self):
        """Make prediction in background thread."""
        if not self.model_trained:
            QMessageBox.warning(
                self,
                "Error",
                "Please train or load a model first."
            )
            return

        days = self.prediction_days_spin.value()

        self.log_message(f"Predicting {days} days ahead...")

        # Disable controls
        self.predict_button.setEnabled(False)
        self.progress_bar.show()

        # Create and start worker
        self.prediction_worker = PredictionWorker(
            self.predictor,
            self.current_ticker,
            days
        )
        self.prediction_worker.progress.connect(self.log_message)
        self.prediction_worker.finished.connect(self.on_prediction_finished)
        self.prediction_worker.error.connect(self.on_prediction_error)
        self.prediction_worker.start()

    def on_prediction_finished(self, predictions, dates):
        """Handle prediction completion."""
        self.progress_bar.hide()
        self.predict_button.setEnabled(True)

        # Plot predictions
        self.chart_widget.plot_predictions(
            predictions,
            dates,
            self.current_ticker
        )

        # Update statistics with predictions
        self.update_prediction_stats(predictions, dates)

        self.log_message(f"Prediction completed: {len(predictions)} days")
        self.statusBar().showMessage("Prediction completed")

    def on_prediction_error(self, error_msg: str):
        """Handle prediction error."""
        self.progress_bar.hide()
        self.predict_button.setEnabled(True)
        QMessageBox.critical(self, "Prediction Error", error_msg)

    def update_statistics(self, data):
        """Update statistics display."""
        stats = f"""
Stock Statistics for {self.current_ticker}
{'=' * 50}

Data Range: {data.index[0].strftime('%Y-%m-%d')} to {data.index[-1].strftime('%Y-%m-%d')}
Total Records: {len(data)}

Price Statistics:
  Current Price: ${data['Close'].iloc[-1]:.2f}
  Highest: ${data['High'].max():.2f}
  Lowest: ${data['Low'].min():.2f}
  Average: ${data['Close'].mean():.2f}
  Std Dev: ${data['Close'].std():.2f}

Volume:
  Average: {data['Volume'].mean():,.0f}
  Max: {data['Volume'].max():,.0f}

Technical Indicators:
"""

        if 'MA_21' in data.columns:
            stats += f"  MA 21: ${data['MA_21'].iloc[-1]:.2f}\n"
        if 'MA_50' in data.columns:
            stats += f"  MA 50: ${data['MA_50'].iloc[-1]:.2f}\n"
        if 'RSI' in data.columns:
            stats += f"  RSI: {data['RSI'].iloc[-1]:.2f}\n"
        if 'MACD' in data.columns:
            stats += f"  MACD: {data['MACD'].iloc[-1]:.2f}\n"

        self.stats_text.setText(stats)

    def update_prediction_stats(self, predictions, dates):
        """Update statistics with predictions."""
        current_text = self.stats_text.toPlainText()

        pred_stats = f"""

Prediction Statistics:
{'=' * 50}

Prediction Period: {dates[0].strftime('%Y-%m-%d')} to {dates[-1].strftime('%Y-%m-%d')}
Number of Days: {len(predictions)}

Predicted Prices:
  Starting: ${predictions[0]:.2f}
  Ending: ${predictions[-1]:.2f}
  Change: ${predictions[-1] - predictions[0]:.2f} ({((predictions[-1] - predictions[0]) / predictions[0] * 100):+.2f}%)

  Highest Predicted: ${predictions.max():.2f}
  Lowest Predicted: ${predictions.min():.2f}
  Average Predicted: ${predictions.mean():.2f}
"""

        self.stats_text.setText(current_text + pred_stats)

    def update_model_info(self, history: dict):
        """Update model information display."""
        info = f"""
Model Information
{'=' * 50}

Stock: {self.current_ticker}
Architecture: LSTM Neural Network

Training Configuration:
  Epochs: {self.epochs_spin.value()}
  Batch Size: {self.batch_spin.value()}
  Sequence Length: {self.sequence_spin.value()}

Training Results:
  Final Loss: {history['loss'][-1]:.6f}
  Final Val Loss: {history['val_loss'][-1]:.6f}
  Final MAE: {history['mae'][-1]:.6f}
  Final Val MAE: {history['val_mae'][-1]:.6f}

Model Summary:
{self.predictor.get_model_summary()}
"""

        self.model_info_text.setText(info)

    def save_model(self):
        """Save trained model to file."""
        if self.predictor.model is None:
            QMessageBox.warning(self, "Error", "No model to save.")
            return

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Save Model",
            str(config.models_dir / f"{self.current_ticker}_model.h5"),
            "Model Files (*.h5)"
        )

        if filename:
            try:
                self.predictor.save_model(self.current_ticker, Path(filename).name)
                self.log_message(f"Model saved to {filename}")
                QMessageBox.information(self, "Success", "Model saved successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Save Error", str(e))

    def load_model(self):
        """Load model from file."""
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Load Model",
            str(config.models_dir),
            "Model Files (*.h5)"
        )

        if filename:
            try:
                self.predictor.load_model(Path(filename))
                self.model_trained = True
                self.predict_button.setEnabled(True)
                self.save_button.setEnabled(True)

                self.log_message(f"Model loaded from {filename}")

                # Update model info
                info = f"Loaded Model\n{'=' * 50}\n\n{self.predictor.get_model_summary()}"
                self.model_info_text.setText(info)

                QMessageBox.information(self, "Success", "Model loaded successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Load Error", str(e))

    def closeEvent(self, event):
        """Handle window close event."""
        # Stop any running workers
        if self.training_worker and self.training_worker.isRunning():
            self.training_worker.terminate()
            self.training_worker.wait()

        if self.prediction_worker and self.prediction_worker.isRunning():
            self.prediction_worker.terminate()
            self.prediction_worker.wait()

        if self.data_fetch_worker and self.data_fetch_worker.isRunning():
            self.data_fetch_worker.terminate()
            self.data_fetch_worker.wait()

        event.accept()
