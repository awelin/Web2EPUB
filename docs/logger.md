# logger.py - Logging Configuration

> **Tip:** This documentation was generated following the `codebase-documentation-generator` skill.

## File Overview

Provides centralized logging setup with configurable verbosity levels and formatted output for CLI usage.

## Location
- Path: `src/web2epub/logger.py`
- Lines: 1-102
- Purpose: Centralized logging configuration

## Imports

| Import | Why Used |
|--------|----------|
| `logging` | Python logging module |
| `sys` | System streams for stderr |
| `Path` | File path operations |

---

## Global Variables

### _logger

**Lines:** 13-14

Global logger instance.

```python
_logger: Optional[logging.Logger] = None
```

---

## Functions

### setup_logger

**Lines:** 17-83

Configure and return the application logger.

#### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| verbose | bool | No | False | Enable debug level logging |
| quiet | bool | No | False | Suppress all output except errors |
| log_file | Optional[Path] | No | None | Optional file path for log output |

#### Return Type

| Type | Description |
|------|-------------|
| logging.Logger | Configured logger instance |

#### Log Levels

| Mode | Level | Output |
|------|-------|--------|
| quiet | ERROR | Only errors |
| default | INFO | Info, warnings, errors |
| verbose | DEBUG | All messages including debug |

#### Format Strings

**Verbose mode:**
```
%(asctime)s [%(levelname)s] %(name)s: %(message)s
```
Example: `2024-01-15 10:30:45 [INFO] web2epub: Converting input.html`

**Default mode:**
```
%(levelname)s: %(message)s
```
Example: `INFO: Converting input.html`

#### Code

```python
def setup_logger(
    verbose: bool = False,
    quiet: bool = False,
    log_file: Optional[Path] = None,
) -> logging.Logger:
    global _logger
    
    # Determine log level
    if quiet:
        level = logging.ERROR
    elif verbose:
        level = logging.DEBUG
    else:
        level = logging.INFO
    
    # Create logger
    logger = logging.getLogger("web2epub")
    logger.setLevel(level)
    
    # Remove existing handlers
    logger.handlers.clear()
    
    # Console handler with formatting
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setLevel(level)
    
    # Format based on verbosity
    if verbose:
        format_str = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    else:
        format_str = "%(levelname)s: %(message)s"
    
    formatter = logging.Formatter(format_str)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # Optional file handler
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)  # Always log debug to file
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    _logger = logger
    return logger
```

---

### get_logger

**Lines:** 86-102

Get the application logger.

#### Return Type

| Type | Description |
|------|-------------|
| logging.Logger | Logger instance |

#### Description

Returns the configured logger instance, creating a default one if not already set up.

```python
def get_logger() -> logging.Logger:
    global _logger
    if _logger is None:
        _logger = setup_logger()
    return _logger
```

---

## Usage

### CLI Usage

The CLI automatically sets up logging based on flags:

```bash
# Default (INFO level)
web2epub convert input.html output.epub

# Verbose (DEBUG level)
web2epub convert input.html output.epub -v

# Quiet (ERROR level only)
web2epub convert input.html output.epub -q
```

### Programmatic Usage

```python
from web2epub.logger import setup_logger, get_logger

# Setup with custom configuration
logger = setup_logger(verbose=True, log_file=Path("output.log"))

# Or get existing logger
logger = get_logger()

# Use the logger
logger.info("Conversion started")
logger.debug("Processing chapter 1")
logger.warning("No images found")
logger.error("Failed to parse HTML")
```

---

## Output Destinations

| Destination | When | Format |
|-------------|------|--------|
| stderr | Always | Formatted based on verbosity |
| file | When log_file specified | Always DEBUG level |

---

## Logger Name

All loggers use the name `"web2epub"` for consistent filtering:

```python
logger = logging.getLogger("web2epub")
```

This allows users to filter logs from this package specifically:

```python
logging.getLogger("web2epub").setLevel(logging.WARNING)
```

---

## Best Practices

1. **Use `get_logger()`** in modules to get the shared logger
2. **Use `setup_logger()`** in main entry points (CLI)
3. **Call once** at application start
4. **Use appropriate levels:**
   - ERROR: Failures that prevent operation
   - WARNING: Unexpected but recoverable issues
   - INFO: Normal operation milestones
   - DEBUG: Detailed diagnostic information
