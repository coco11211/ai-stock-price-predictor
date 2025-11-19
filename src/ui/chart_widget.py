"""Interactive stock price chart widget."""

import numpy as np
import pandas as pd
from datetime import datetime
from typing import Optional

import pyqtgraph as pg
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from ..utils.logger import logger


class StockChartWidget(QWidget):
    """Interactive stock price chart with predictions."""

    def __init__(self, parent=None):
        """Initialize chart widget."""
        super().__init__(parent)

        self.historical_data: Optional[pd.DataFrame] = None
        self.predictions: Optional[np.ndarray] = None
        self.prediction_dates: Optional[pd.DatetimeIndex] = None

        self.init_ui()

    def init_ui(self):
        """Initialize user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Create plot widget
        pg.setConfigOptions(antialias=True)
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setBackground('#1e1e2e')
        self.plot_widget.showGrid(x=True, y=True, alpha=0.3)

        # Configure axes
        self.plot_widget.setLabel('left', 'Price', units='$')
        self.plot_widget.setLabel('bottom', 'Date')
        self.plot_widget.addLegend(offset=(10, 10))

        # Style
        axis_pen = pg.mkPen(color='#cdd6f4', width=1)
        self.plot_widget.getAxis('left').setPen(axis_pen)
        self.plot_widget.getAxis('bottom').setPen(axis_pen)
        self.plot_widget.getAxis('left').setTextPen('#cdd6f4')
        self.plot_widget.getAxis('bottom').setTextPen('#cdd6f4')

        layout.addWidget(self.plot_widget)

        # Info label
        self.info_label = QLabel()
        self.info_label.setObjectName("header")
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.info_label)

    def plot_historical_data(self, data: pd.DataFrame, ticker: str):
        """
        Plot historical stock data.

        Args:
            data: Stock data DataFrame
            ticker: Stock ticker symbol
        """
        try:
            self.historical_data = data
            self.plot_widget.clear()

            # Convert dates to timestamps
            dates = data.index.astype(np.int64) // 10**9  # Convert to Unix timestamp

            # Plot closing prices
            price_pen = pg.mkPen(color='#89b4fa', width=2)
            self.plot_widget.plot(
                dates,
                data['Close'].values,
                pen=price_pen,
                name='Historical Price'
            )

            # Plot moving averages if available
            if 'MA_21' in data.columns:
                ma_pen = pg.mkPen(color='#a6e3a1', width=1.5, style=Qt.PenStyle.DashLine)
                self.plot_widget.plot(
                    dates,
                    data['MA_21'].values,
                    pen=ma_pen,
                    name='MA 21'
                )

            if 'MA_50' in data.columns:
                ma50_pen = pg.mkPen(color='#f9e2af', width=1.5, style=Qt.PenStyle.DashLine)
                self.plot_widget.plot(
                    dates,
                    data['MA_50'].values,
                    pen=ma50_pen,
                    name='MA 50'
                )

            # Update info
            last_price = data['Close'].iloc[-1]
            last_date = data.index[-1].strftime('%Y-%m-%d')
            self.info_label.setText(
                f"{ticker} - Last Price: ${last_price:.2f} ({last_date})"
            )

            logger.info(f"Plotted historical data for {ticker}")

        except Exception as e:
            logger.error(f"Error plotting historical data: {str(e)}")

    def plot_predictions(
        self,
        predictions: np.ndarray,
        dates: pd.DatetimeIndex,
        ticker: str
    ):
        """
        Plot predictions on the chart.

        Args:
            predictions: Predicted prices
            dates: Prediction dates
            ticker: Stock ticker symbol
        """
        try:
            self.predictions = predictions
            self.prediction_dates = dates

            # Convert dates to timestamps
            pred_dates = dates.astype(np.int64) // 10**9

            # Plot predictions
            pred_pen = pg.mkPen(color='#f38ba8', width=2, style=Qt.PenStyle.DashLine)
            self.plot_widget.plot(
                pred_dates,
                predictions,
                pen=pred_pen,
                name='Predictions',
                symbol='o',
                symbolSize=6,
                symbolBrush='#f38ba8'
            )

            # Connect historical to predictions
            if self.historical_data is not None:
                last_hist_date = self.historical_data.index[-1].value // 10**9
                last_hist_price = self.historical_data['Close'].iloc[-1]
                first_pred_date = pred_dates[0]
                first_pred_price = predictions[0]

                connector_pen = pg.mkPen(color='#6c7086', width=1, style=Qt.PenStyle.DotLine)
                self.plot_widget.plot(
                    [last_hist_date, first_pred_date],
                    [last_hist_price, first_pred_price],
                    pen=connector_pen
                )

            # Update info
            avg_predicted = np.mean(predictions)
            change_pct = ((predictions[-1] - predictions[0]) / predictions[0]) * 100

            info_text = (
                f"{ticker} - Predictions: ${predictions[0]:.2f} → ${predictions[-1]:.2f} "
                f"({change_pct:+.2f}%) | Avg: ${avg_predicted:.2f}"
            )
            self.info_label.setText(info_text)

            logger.info("Plotted predictions on chart")

        except Exception as e:
            logger.error(f"Error plotting predictions: {str(e)}")

    def clear_chart(self):
        """Clear all plots from the chart."""
        self.plot_widget.clear()
        self.info_label.clear()
        self.historical_data = None
        self.predictions = None
        self.prediction_dates = None

    def export_chart_image(self, filename: str):
        """
        Export chart as image.

        Args:
            filename: Output filename
        """
        exporter = pg.exporters.ImageExporter(self.plot_widget.plotItem)
        exporter.export(filename)
        logger.info(f"Chart exported to {filename}")
