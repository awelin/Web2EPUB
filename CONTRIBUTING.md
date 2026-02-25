# Contributing to Web2EPUB

Thank you for your interest in contributing to Web2EPUB!

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported
2. Create a new issue with:
   - Clear title describing the bug
   - Steps to reproduce
   - Expected vs actual behavior
   - Environment details (OS, Python version)

### Suggesting Features

1. Open a new issue with `[Feature Request]` prefix
2. Describe the feature and its use case
3. Explain why this would be beneficial

### Pull Requests

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make your changes
4. Run tests: `pytest`
5. Run linters: `black src/ tests/ && isort src/ tests/ && flake8 src/ tests/`
6. Commit with clear messages
7. Push to your fork and submit a PR

### Development Setup

```bash
git clone https://github.com/web2epub/web2epub.git
cd web2epub
uv sync --dev
pytest
```

## Code Style

- Follow PEP 8
- Use Black for formatting
- Use isort for imports
- Add type hints where possible

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
