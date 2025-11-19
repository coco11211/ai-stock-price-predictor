# AI Stock Price Predictor

A production-ready Windows 11 application for predicting stock prices using LSTM neural networks and real-time market data.

## Features

### Core Functionality
- **Real-time Stock Data**: Fetch live stock data from Yahoo Finance
- **LSTM Neural Network**: Advanced deep learning model for price prediction
- **Technical Indicators**: Automatic calculation of MA, EMA, MACD, RSI, Bollinger Bands
- **Interactive Charts**: Beautiful, interactive price charts with predictions
- **Multi-day Predictions**: Predict stock prices up to 365 days ahead
- **Model Management**: Save and load trained models for reuse

### User Interface
- **Modern Dark Theme**: Professional Windows 11-style dark theme
- **Intuitive Controls**: Easy-to-use interface for all skill levels
- **Real-time Feedback**: Live progress updates during training and prediction
- **Comprehensive Statistics**: Detailed analysis of stock data and predictions
- **Tabbed Interface**: Organized view of charts, statistics, and model information

### Technical Features
- **Background Processing**: Non-blocking UI with threaded operations
- **Error Handling**: Robust error handling and user feedback
- **Logging System**: Comprehensive logging for debugging
- **Configuration Management**: Flexible configuration system
- **Data Preprocessing**: Automatic data scaling and sequence preparation
- **Model Callbacks**: Early stopping, learning rate reduction, checkpointing

## Screenshots

### Main Application Window
The application features a modern dark theme with:
- Left panel: Stock selection and training controls
- Right panel: Interactive charts and analysis
- Status bar: Real-time operation feedback

### Prediction Chart
- Blue line: Historical stock prices
- Red dashed line: Future price predictions
- Green/Yellow lines: Moving averages
- Interactive zoom and pan

## Installation

### Requirements
- Windows 11 (or Windows 10)
- Python 3.10 or higher
- 8GB RAM minimum (16GB recommended for training)
- Internet connection for fetching stock data

### Quick Start

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/ai-stock-price-predictor.git
cd ai-stock-price-predictor
```

2. **Create virtual environment**
```bash
python -m venv venv
venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the application**
```bash
python main.py
```

### Building Executable

To build a standalone Windows executable:

```bash
python build.py
```

The executable will be created in `dist/StockPredictor/StockPredictor.exe`

## Usage Guide

### 1. Fetch Stock Data

1. Enter a stock ticker symbol (e.g., AAPL, GOOGL, MSFT, TSLA)
2. Select the data period (1mo to max)
3. Click "Fetch Stock Data"
4. Wait for data to load and display on the chart

### 2. Train the Model

1. After fetching data, configure training parameters:
   - **Epochs**: Number of training iterations (default: 50)
   - **Batch Size**: Training batch size (default: 32)
   - **Sequence Length**: Number of days to use for prediction (default: 60)

2. Click "Train Model"
3. Confirm the training dialog
4. Wait for training to complete (may take several minutes)
5. Review training metrics in the "Model Information" tab

### 3. Make Predictions

1. After training, set the number of days to predict (1-365)
2. Click "Make Prediction"
3. View predictions on the chart (red dashed line)
4. Review prediction statistics in the "Statistics & Analysis" tab

### 4. Save/Load Models

**Save Model:**
- Click "Save Model" after training
- Choose a location and filename
- Model is saved in .h5 format

**Load Model:**
- Click "Load Model"
- Select a previously saved .h5 model file
- Model is ready for predictions

## Configuration

Configuration is stored in `config/default_settings.json`:

```json
{
  "model": {
    "sequence_length": 60,
    "prediction_days": 30,
    "lstm_units": [128, 64, 32],
    "dropout_rate": 0.2,
    "epochs": 50,
    "batch_size": 32
  }
}
```

You can modify these settings or they will be overridden by UI controls.

## Architecture

### Project Structure
```
ai-stock-price-predictor/
├── src/
│   ├── ui/              # User interface components
│   │   ├── main_window.py      # Main application window
│   │   ├── chart_widget.py     # Interactive chart widget
│   │   ├── workers.py          # Background worker threads
│   │   └── styles.py           # Dark theme stylesheet
│   ├── ml/              # Machine learning components
│   │   └── predictor.py        # LSTM prediction model
│   ├── data/            # Data management
│   │   └── stock_data.py       # Stock data fetching and preprocessing
│   └── utils/           # Utilities
│       ├── config.py           # Configuration management
│       └── logger.py           # Logging system
├── config/              # Configuration files
├── models/              # Saved ML models
├── data/                # Downloaded stock data
├── logs/                # Application logs
├── tests/               # Unit tests
├── main.py              # Application entry point
├── build.py             # Build script
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

### Technologies Used

- **UI Framework**: PyQt6
- **ML Framework**: TensorFlow/Keras
- **Data Processing**: pandas, numpy, scikit-learn
- **Stock Data**: yfinance
- **Visualization**: pyqtgraph, matplotlib
- **Packaging**: PyInstaller

## Model Details

### LSTM Architecture

The model uses a stacked LSTM architecture:

1. **Input Layer**: Sequence of 60 days of stock prices
2. **LSTM Layer 1**: 128 units with dropout (0.2)
3. **LSTM Layer 2**: 64 units with dropout (0.2)
4. **LSTM Layer 3**: 32 units with dropout (0.2)
5. **Output Layer**: Dense layer (1 unit) - predicted price

### Training Process

1. Data is fetched from Yahoo Finance
2. Prices are normalized using MinMaxScaler
3. Sequences of 60 days are created
4. Model is trained with:
   - Optimizer: Adam
   - Loss: Mean Squared Error
   - Metrics: MAE, MAPE
   - Callbacks: EarlyStopping, ReduceLROnPlateau, ModelCheckpoint

### Prediction Process

1. Latest 60 days of data are fetched
2. Data is normalized using the same scaler
3. Model predicts the next day's price
4. Prediction is fed back for multi-day predictions
5. Results are inverse-transformed to original scale

## Performance Tips

### For Better Predictions
- Use at least 2 years of historical data
- Train with 50+ epochs (with early stopping)
- Use default sequence length of 60 days
- Retrain models periodically with fresh data

### For Faster Training
- Reduce number of epochs
- Increase batch size
- Use shorter data periods
- Use GPU if available (requires CUDA setup)

## Troubleshooting

### Common Issues

**Application won't start**
- Ensure Python 3.10+ is installed
- Activate virtual environment
- Install all requirements: `pip install -r requirements.txt`

**Can't fetch stock data**
- Check internet connection
- Verify ticker symbol is correct
- Try a different period
- Some symbols may not be available

**Training is very slow**
- Reduce number of epochs
- Increase batch size
- Close other applications
- Use a GPU if available

**Predictions seem inaccurate**
- Stock prediction is inherently uncertain
- Try training with more data
- Increase number of epochs
- Use longer sequence length
- Consider market volatility

## Limitations

- **Not Financial Advice**: This tool is for educational purposes only
- **No Guarantees**: Past performance doesn't guarantee future results
- **Market Volatility**: Sudden market changes can't be predicted
- **Data Dependency**: Predictions are only as good as the training data

## Testing

Run tests with pytest:

```bash
pytest tests/
```

Run specific test file:

```bash
pytest tests/test_predictor.py
```

## Development

### Setting up development environment

```bash
# Install development dependencies
pip install -r requirements.txt

# Run code formatting
black src/ tests/

# Run linting
flake8 src/ tests/
```

### Adding new features

1. Create feature branch
2. Implement changes
3. Add tests
4. Update documentation
5. Submit pull request

## License

MIT License - see LICENSE file for details

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing issues for solutions
- Review the troubleshooting section

## Roadmap

Future enhancements:
- [ ] Multiple stock comparison
- [ ] Portfolio analysis
- [ ] More ML models (GRU, Transformer)
- [ ] News sentiment analysis integration
- [ ] Export predictions to Excel/CSV
- [ ] Automated trading signals
- [ ] Cloud model training
- [ ] Mobile app version

## Acknowledgments

- Yahoo Finance for stock data API
- TensorFlow team for the ML framework
- PyQt team for the UI framework
- The open-source community

## Version History

### Version 1.0.0 (Current)
- Initial release
- LSTM-based prediction
- Interactive UI with dark theme
- Model save/load functionality
- Real-time stock data fetching
- Technical indicators
- Windows executable support

---

**Disclaimer**: This software is for educational and research purposes only. It is not intended as financial advice. Always consult with a qualified financial advisor before making investment decisions.
