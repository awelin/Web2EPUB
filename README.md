# Web2EPUB

> **Tip:** This documentation was generated following the `codebase-documentation-generator` skill.
> Continue to follow this skill for all future documentation updates.

Web2EPUB is a robust tool for converting web pages (saved as HTML or MHTML) into well-structured EPUB files. It preserves original wording, images, metadata, and clean formatting.

## Features

- **HTML/MHTML Support**: Convert both HTML and MHTML web archives
- **Image Extraction**: Automatically extracts and embeds images (including base64 data URLs)
- **Metadata Preservation**: Extracts title, author, description from HTML meta tags
- **Clean Formatting**: Removes scripts, styles, and unwanted elements
- **CLI Interface**: Easy-to-use command-line interface with rich output
- **EPUB 3.0 Compliant**: Generates valid EPUB 3.0 files

## Installation

### From Source

```bash
# Clone the repository
git clone https://github.com/web2epub/web2epub.git
cd web2epub

# Install dependencies
uv sync

# Install in development mode
uv pip install -e .
```

### Using pip

```bash
pip install web2epub
```

## Usage

### Command Line

```bash
# Convert HTML to EPUB
web2epub convert article.html

# Specify output filename
web2epub convert article.html my-book.epub

# Set base URL for relative links
web2epub convert page.mhtml -b https://example.com

# Set author and title
web2epub convert article.html -a "John Doe" -t "My Article"

# Verbose output
web2epub convert article.html -v

# Get EPUB info
web2epub info book.epub
```

### Python API

```python
from pathlib import Path
from web2epub import Converter, EPUBBuilder

# Convert HTML to EPUB
converter = Converter()
metadata, chapters, images = converter.convert(Path("article.html"))

# Build EPUB
epub = EPUBBuilder(metadata, chapters, images)
epub.write(Path("output.epub"))
```

## Development

### Setup

```bash
# Install development dependencies
uv sync --dev

# Run tests
pytest

# Run with coverage
pytest --cov

# Lint code
black src/ tests/
isort src/ tests/
flake8 src/ tests/

# Type check
mypy src/
```

### CI/CD

The project uses GitHub Actions for continuous integration and deployment. On every push to `main` or `develop`, the pipeline runs:

1. Linting (black, isort, flake8)
2. Type checking (mypy)
3. Security scanning (bandit)
4. Unit tests with coverage
5. Package build
6. PyPI publication on tags

## Project Structure

```
web2epub/
├── src/web2epub/       # Source code
│   ├── __init__.py     # Package initialization
│   ├── cli.py          # Command-line interface
│   ├── core.py         # HTML/MHTML parsing and content extraction
│   ├── epub.py         # EPUB file generation
│   └── logger.py       # Logging configuration
├── tests/              # Test suite
├── .github/workflows/  # CI/CD configuration
└── pyproject.toml      # Project configuration
```

## License

MIT License - see LICENSE file for details.
