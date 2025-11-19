# Installation Guide

## Windows 11 Installation

### Option 1: Run from Source (Recommended for Development)

#### Prerequisites
- Windows 11 (or Windows 10)
- Python 3.10 or higher ([Download Python](https://www.python.org/downloads/))
- Git ([Download Git](https://git-scm.com/downloads))

#### Steps

1. **Open PowerShell or Command Prompt**

2. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/ai-stock-price-predictor.git
   cd ai-stock-price-predictor
   ```

3. **Create virtual environment**
   ```bash
   python -m venv venv
   ```

4. **Activate virtual environment**
   ```bash
   venv\Scripts\activate
   ```

5. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

6. **Run the application**
   ```bash
   python main.py
   ```

### Option 2: Run Standalone Executable (Coming Soon)

1. Download the latest release from the Releases page
2. Extract the ZIP file
3. Run `StockPredictor.exe`

### Building Your Own Executable

If you want to build the executable yourself:

1. **Install PyInstaller**
   ```bash
   pip install pyinstaller
   ```

2. **Run the build script**
   ```bash
   python build.py
   ```

3. **Find the executable**
   ```
   dist\StockPredictor\StockPredictor.exe
   ```

## Troubleshooting

### Python not found
- Make sure Python is added to PATH during installation
- Restart your terminal after installing Python

### Permission errors
- Run PowerShell/Command Prompt as Administrator
- Check antivirus isn't blocking the application

### Module import errors
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt --force-reinstall`

### TensorFlow installation issues
- TensorFlow requires Visual C++ Redistributable
- Download from: https://aka.ms/vs/17/release/vc_redist.x64.exe

### PyQt6 errors
- Update graphics drivers
- Try: `pip install PyQt6 --force-reinstall`

## System Requirements

### Minimum Requirements
- Windows 10/11 64-bit
- Intel Core i5 or equivalent
- 8 GB RAM
- 2 GB free disk space
- Internet connection

### Recommended Requirements
- Windows 11 64-bit
- Intel Core i7 or equivalent
- 16 GB RAM
- 5 GB free disk space
- High-speed internet connection
- Dedicated GPU (for faster training)

## GPU Support (Optional)

For faster model training with GPU:

1. **Install CUDA Toolkit**
   - Download from NVIDIA website
   - Requires NVIDIA GPU with CUDA support

2. **Install cuDNN**
   - Download from NVIDIA

3. **Install TensorFlow GPU**
   ```bash
   pip install tensorflow-gpu==2.15.0
   ```

Note: GPU support is optional and not required for the application to work.

## Verifying Installation

Run this command to verify everything is working:

```bash
python -c "import PyQt6; import tensorflow; import yfinance; print('All dependencies OK!')"
```

If you see "All dependencies OK!", you're ready to go!

## Next Steps

- Read the [README.md](README.md) for usage instructions
- Check out the [User Guide](README.md#usage-guide)
- Join our community discussions

## Getting Help

If you encounter issues:
1. Check the [Troubleshooting](#troubleshooting) section
2. Search existing [GitHub Issues](https://github.com/yourusername/ai-stock-price-predictor/issues)
3. Create a new issue with:
   - Your Windows version
   - Python version (`python --version`)
   - Error message
   - Steps to reproduce
