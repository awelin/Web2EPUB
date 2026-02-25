# cli.py - Command Line Interface

> **Tip:** This documentation was generated following the `codebase-documentation-generator` skill.

## File Overview

Provides CLI functionality using Click with rich output formatting. **Now supports direct URL conversion!**

## Location
- Path: `src/web2epub/cli.py`
- Lines: 1-240
- Purpose: User-facing command-line interface - **now with URL support**

## Imports

| Import | Why Used |
|--------|----------|
| `click` | CLI framework |
| `rich.console` | Rich terminal output |
| `rich.progress` | Progress spinners |
| `rich.table` | Formatted tables |
| `zipfile` | Read EPUB info |
| `requests` | **NEW: Fetch web pages from URLs** |
| `urllib.parse` | **NEW: Parse URLs for filename extraction** |

---

## Installation

### Install the package

```bash
cd /path/to/Web2EPUB
uv pip install -e .
```

### Make it available everywhere

Create a symlink to make `web2epub` accessible from any directory:

```bash
ln -sf /path/to/Web2EPUB/.venv/bin/web2epub ~/.local/bin/web2epub
```

Add to PATH if not already in `.bashrc`:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

### Verify installation

```bash
web2epub --help
```

---

## CLI Commands

### cli (Group)

**Lines:** 24-33

Main CLI group.

```python
@click.group()
@click.version_option(version=__version__, prog_name="web2epub")
def cli():
    """
    Web2EPUB - Convert web pages (HTML/MHTML) to EPUB files.
    
    This tool converts saved web pages into well-structured EPUB
    files with original wording, images, metadata, and clean formatting.
    """
    pass
```

---

### convert (Command)

**Lines:** 36-180

Convert HTML, MHTML file OR URL to EPUB. **Now extracts ALL visible content like Ctrl+A!**

#### Arguments

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| input_source | str | Yes | **Path to HTML/MHTML file OR URL to fetch** |
| output_file | Optional[Path] | No | Output EPUB path |

#### Options

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| --base-url | -b | str | None | Base URL for resolving relative links (auto-detected for URLs) |
| --author | -a | str | None | Author name for the book |
| --title | -t | str | None | Book title (default: from HTML title or filename) |
| --lang | -l | str | "en" | Language code |
| --verbose | -v | flag | False | Enable verbose output |
| --quiet | -q | flag | False | Suppress all output except errors |

#### Function Signature

```python
@cli.command()
@click.argument("input_source", type=str)
@click.argument("output_file", type=click.Path(path_type=Path), required=False)
@click.option("--base-url", "-b", type=str, help="Base URL for resolving relative links")
@click.option("--author", "-a", type=str, help="Author name for the book")
@click.option("--title", "-t", type=str, help="Title for the book")
@click.option("--lang", "-l", type=str, default="en", help="Language code")
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose output")
@click.option("--quiet", "-q", is_flag=True, help="Suppress all output except errors")
def convert(
    input_source: str,
    output_file: Optional[Path],
    base_url: Optional[str],
    author: Optional[str],
    title: Optional[str],
    lang: str,
    verbose: bool,
    quiet: bool,
):
```

#### URL Detection

The convert command automatically detects if the input is a URL:
- If `input_source` starts with `http://` or `https://`, it's treated as a URL
- Otherwise, it's treated as a local file path

**NEW - URL Processing:**
1. Detect if input is URL (starts with http:// or https://)
2. Fetch HTML content using requests library
3. Save to temporary file
4. Extract ALL visible content (like Ctrl+C)
5. Auto-detect base_url from the URL
6. Generate output filename from URL path

#### Usage Examples

```bash
# Basic conversion (file)
web2epub convert article.html book.epub

# MHTML file conversion
web2epub convert page.mhtml -b https://example.com

# NEW: URL conversion - extract ALL content from webpage!
web2epub convert https://example.com/article book.epub

# With author
web2epub convert https://example.com/article -a "John Doe"

# Verbose output
web2epub convert page.html -v
```
web2epub convert article.html book.epub

# With base URL for image resolution
web2epub convert page.mhtml -b https://example.com

# Override metadata
web2epub convert page.html -a "John Doe" -t "My Book"

# Verbose output for debugging
web2epub convert page.html -v

# Quiet mode (errors only)
web2epub convert page.html -q

# Full example with all options
web2epub convert input/page.mhtml -b https://example.com -a "Author" -t "Title" -l en -v
```

#### Processing Flow

1. Setup logging based on verbose/quiet flags
2. Run conversion using `Converter` class
3. Apply CLI overrides to metadata
4. Build EPUB using `EPUBBuilder` class
5. Display result summary (unless quiet mode)

---

### info (Command)

**Lines:** 156-199

Display information about an EPUB file.

#### Arguments

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| epub_file | Path | Yes | Path to EPUB file |

#### Function Signature

```python
@cli.command()
@click.argument("epub_file", type=click.Path(exists=True, path_type=Path))
def info(epub_file: Path):
```

#### Usage

```bash
web2epub info book.epub
```

#### Output

- Total files count
- Total size in bytes
- Package document contents (if available)

---

### _display_result

**Lines:** 202-232

Internal function to display conversion result summary.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| output_file | Path | Yes | Output file path |
| metadata | BookMetadata | Yes | Book metadata |
| chapters | list | Yes | List of chapters |
| images | dict | Yes | Dictionary of images |

Displays a Rich table with:
- Title
- Author (if available)
- Language
- Chapters count
- Images count
- Output path

---

### main

**Lines:** 235-237

Main entry point for CLI.

```python
def main():
    """Main entry point for CLI."""
    cli()
```

---

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| File not found | Invalid input path | Check input file exists |
| Invalid EPUB | Corrupted EPUB file | Verify EPUB with epubcheck |
| Conversion error | Malformed HTML or MHTML | Check input with verbose mode |

---

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Error occurred |

---

## Rich Features Used

- **SpinnerColumn**: Shows progress spinner during conversion
- **TextColumn**: Displays task descriptions
- **Table**: Displays conversion summary
- **Console**: Rich terminal output with colors
