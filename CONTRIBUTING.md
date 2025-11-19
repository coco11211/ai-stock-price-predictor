# Contributing to AI Stock Price Predictor

Thank you for considering contributing to this project! Here are some guidelines to help you get started.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/ai-stock-price-predictor.git`
3. Create a virtual environment: `python -m venv venv`
4. Activate it: `venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Unix)
5. Install dependencies: `pip install -r requirements.txt`
6. Create a feature branch: `git checkout -b feature/your-feature-name`

## Development Guidelines

### Code Style

- Follow PEP 8 guidelines
- Use meaningful variable and function names
- Add docstrings to all functions and classes
- Keep functions focused and single-purpose
- Use type hints where appropriate

### Code Formatting

We use `black` for code formatting:

```bash
black src/ tests/
```

### Linting

We use `flake8` for linting:

```bash
flake8 src/ tests/
```

### Testing

- Write tests for all new features
- Ensure all tests pass before submitting PR
- Aim for >80% code coverage

Run tests:
```bash
pytest tests/
```

### Commit Messages

Use clear, descriptive commit messages:

```
Add feature: Description of the feature

- Bullet point details
- More details
```

### Pull Requests

1. Update documentation if needed
2. Add tests for new functionality
3. Ensure all tests pass
4. Update README.md if necessary
5. Submit PR with clear description

### Areas for Contribution

- **Features**: New ML models, UI improvements, data sources
- **Bug Fixes**: Report and fix bugs
- **Documentation**: Improve docs, add examples
- **Testing**: Increase test coverage
- **Performance**: Optimize code, reduce memory usage
- **UI/UX**: Improve user interface and experience

## Questions?

Open an issue for questions or discussions.

Thank you for contributing!
