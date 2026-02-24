# Web2EPUB Documentation

> **Tip:** This documentation was generated following the `codebase-documentation-generator` skill.

Welcome to the Web2EPUB package documentation. This directory contains comprehensive documentation for all source files.

---

## Documentation Files

| File | Description |
|------|-------------|
| [core.md](core.md) | HTML/MHTML Converter - Parsing, extraction, and chapter detection |
| [epub.md](epub.md) | EPUB Builder - Creates valid EPUB 3.0 files |
| [cli.md](cli.md) | Command Line Interface - User-facing CLI commands |
| [logger.md](logger.md) | Logging Configuration - Centralized logging setup |

---

## Quick Links

### Python API

```python
from pathlib import Path
from web2epub import Converter, EPUBBuilder

# Convert HTML/MHTML to structured data
converter = Converter()
metadata, chapters, images = converter.convert(Path("input.html"))

# Build EPUB file
epub = EPUBBuilder(metadata, chapters, images)
epub.write(Path("output.epub"))
```

### CLI Usage

```bash
# Basic conversion
uv run web2epub convert input/page.html output/book.epub

# With options
uv run web2epub convert input/page.mhtml -b https://example.com -a "Author" -t "Title" -v
```

---

## Package Structure

```
src/web2epub/
├── __init__.py    # Package exports: Converter, EPUBBuilder, __version__
├── cli.py         # CLI commands: convert, info
├── core.py        # Core conversion logic
├── epub.py        # EPUB file generation
└── logger.py      # Logging configuration
```

---

## Related Documentation

- [README.md](../README.md) - Project overview and installation
- [plan/PLAN.md](../plan/PLAN.md) - Implementation plan
