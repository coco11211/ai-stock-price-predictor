# User Guide

## Quick Start Guide

### First Time Setup

1. Run `setup.bat` to install dependencies
2. Run `run.bat` to launch the application
3. Wait for the main window to appear

### Basic Workflow

```
Fetch Data → Train Model → Make Predictions → Save Model
```

## Detailed Instructions

### 1. Fetching Stock Data

**Step by Step:**

1. In the "Stock Selection" panel:
   - Enter a ticker symbol (e.g., AAPL for Apple)
   - Select a time period (recommended: 2y for 2 years)
   - Click "Fetch Stock Data"

2. Wait for data to load (usually 5-10 seconds)

3. View the historical chart in the right panel

**Tips:**
- Use well-known tickers: AAPL, GOOGL, MSFT, TSLA, AMZN
- Longer periods (2y-5y) provide better training data
- Check the "Statistics & Analysis" tab for data details

### 2. Training the Model

**Step by Step:**

1. After data is loaded, configure training in "Model Training" panel:
   - **Epochs**: 50-100 (more = better but slower)
   - **Batch Size**: 32 (standard, use 64 for faster training)
   - **Sequence**: 60 days (standard lookback period)

2. Click "Train Model"

3. Confirm the training dialog (training can take 5-20 minutes)

4. Monitor progress in the Status panel

5. Training completes automatically when:
   - All epochs finish, OR
   - Early stopping triggers (no improvement)

**Tips:**
- First training takes longer (TensorFlow initialization)
- Close other applications for better performance
- Don't interrupt training once started
- Check "Model Information" tab after training

### 3. Making Predictions

**Step by Step:**

1. After training completes, in "Prediction" panel:
   - Set "Days Ahead" (1-365)
   - Recommended: 30 days for monthly forecast

2. Click "Make Prediction"

3. View predictions on the chart:
   - Blue line: Historical prices
   - Red dashed line: Predictions

4. Check "Statistics & Analysis" for detailed numbers

**Understanding Predictions:**
- Predictions are probabilistic, not guaranteed
- Shorter term (1-30 days) more reliable
- Longer term (90+ days) less accurate
- Market events can't be predicted

### 4. Saving and Loading Models

**Saving a Model:**

1. After training, click "Save Model"
2. Choose a location and filename
3. Model saved as .h5 file

**Loading a Model:**

1. Click "Load Model"
2. Select a .h5 model file
3. Model is ready for predictions

**Tips:**
- Save models for each stock separately
- Name files clearly: `AAPL_2024_model.h5`
- Models can be reused without retraining
- Retrain periodically with new data

## UI Overview

### Left Panel

**Stock Selection**
- Enter ticker symbols
- Choose data period
- Fetch historical data

**Model Training**
- Configure training parameters
- Start training process

**Prediction**
- Set prediction timeframe
- Generate forecasts

**Model Management**
- Save trained models
- Load existing models

**Status**
- View progress
- Monitor operations
- See log messages

### Right Panel (Tabs)

**Price Chart**
- Interactive stock price chart
- Historical data visualization
- Prediction overlay
- Moving averages

**Statistics & Analysis**
- Data statistics
- Price metrics
- Technical indicators
- Prediction details

**Model Information**
- Model architecture
- Training metrics
- Performance stats

## Common Tasks

### Comparing Different Stocks

1. Fetch and train model for Stock A
2. Save the model
3. Fetch data for Stock B
4. Train new model for Stock B
5. Compare predictions

### Improving Predictions

1. Use longer historical data (2y-5y)
2. Increase epochs (100-200)
3. Retrain with fresh data periodically
4. Use default sequence length (60)

### Exporting Charts

Currently not supported in UI. Future feature.

Workaround: Use screenshot tool (Windows + Shift + S)

## Keyboard Shortcuts

Currently not implemented. Using mouse only.

## Tips and Best Practices

### For Accurate Predictions
- ✓ Use 2+ years of historical data
- ✓ Train with 50+ epochs
- ✓ Validate with recent market trends
- ✓ Consider multiple indicators
- ✗ Don't rely solely on predictions
- ✗ Don't ignore market news
- ✗ Don't use for real trading without verification

### For Fast Training
- ✓ Increase batch size (64)
- ✓ Use shorter data periods
- ✓ Reduce epochs (but less accurate)
- ✓ Close other applications
- ✗ Don't interrupt training
- ✗ Don't use computer heavily during training

### For Best Performance
- ✓ Fetch data during off-peak hours
- ✓ Save models after training
- ✓ Reuse saved models
- ✓ Update data periodically
- ✗ Don't train on very old data only
- ✗ Don't use expired models

## Troubleshooting

### "No data found for ticker"
- Check ticker symbol spelling
- Verify stock is publicly traded
- Try different period
- Check internet connection

### "Training is very slow"
- Normal for first time (TensorFlow setup)
- Close other applications
- Reduce epochs or batch size
- Consider GPU support

### "Predictions seem wrong"
- Market volatility affects accuracy
- Retrain with more data
- Increase training epochs
- Check if recent major news affected stock

### Application freezes during training
- Normal - training is CPU intensive
- Don't close application
- Wait for completion
- Check Status panel for progress

### Can't save model
- Check disk space
- Verify write permissions
- Try different location
- Close and restart app

## FAQ

**Q: How accurate are the predictions?**
A: Predictions are estimates based on historical patterns. Accuracy varies with market conditions. Use as one of many tools, not as guaranteed forecasts.

**Q: Can I use this for real trading?**
A: This is an educational tool. Consult financial advisors before making investment decisions.

**Q: How often should I retrain?**
A: Weekly or monthly for active stocks. Whenever major market changes occur.

**Q: What's the best epoch count?**
A: 50-100 for balance of speed and accuracy. More isn't always better due to overfitting.

**Q: Can I predict multiple stocks?**
A: One at a time. Save models and switch between tickers.

**Q: Does it work offline?**
A: No - requires internet for fetching stock data. Training and prediction work offline after data is fetched.

**Q: GPU support?**
A: Optional. Requires CUDA setup. See INSTALL.md for details.

## Getting Help

- Check this guide first
- Read README.md
- See INSTALL.md for setup issues
- Open GitHub issue for bugs
- Join community discussions

## Glossary

- **Ticker**: Stock symbol (e.g., AAPL)
- **Epoch**: One complete pass through training data
- **Batch Size**: Number of samples processed together
- **Sequence Length**: Days of history used for prediction
- **LSTM**: Long Short-Term Memory neural network
- **MAE**: Mean Absolute Error (accuracy metric)
- **MAPE**: Mean Absolute Percentage Error
- **Moving Average (MA)**: Average price over period
- **RSI**: Relative Strength Index (momentum indicator)
- **MACD**: Moving Average Convergence Divergence

---

**Remember**: This tool is for educational purposes. Always do your own research and consult professionals before making investment decisions.
