# Contributing to scripts4nep

Thank you for your interest in contributing to scripts4nep!

## How to Contribute

### Reporting Bugs

Please use the GitHub issue tracker to report bugs. Include:
- A clear description of the bug
- Steps to reproduce
- Expected vs actual behavior
- Your environment (OS, Python version, etc.)

### Suggesting Features

Feature requests are welcome! Please:
- Check if the feature has already been requested
- Clearly describe the feature and its use case
- Explain why it would be useful to most users

### Code Contributions

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests if applicable
5. Ensure all tests pass (`pytest`)
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

### Code Style

- Follow PEP 8 guidelines
- Use meaningful variable names
- Add docstrings to functions and classes
- Keep functions focused and concise

### Testing

- Write tests for new features
- Ensure existing tests pass
- Aim for good test coverage

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/scripts4nep.git
cd scripts4nep

# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest
```

## Questions?

Feel free to open an issue for any questions about contributing!
