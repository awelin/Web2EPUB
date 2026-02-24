"""
Logging configuration for Web2EPUB

Provides centralized logging setup with configurable verbosity levels
and formatted output for CLI usage.
"""

import logging
import sys
from pathlib import Path
from typing import Optional

# Global logger instance
_logger: Optional[logging.Logger] = None


def setup_logger(
    verbose: bool = False,
    quiet: bool = False,
    log_file: Optional[Path] = None,
) -> logging.Logger:
    """
    Configure and return the application logger.
    
    Sets up console and optional file logging with appropriate
    formatting and level based on verbosity flags.
    
    | Parameter | Type | Required | Default | Description |
    |-----------|------|----------|---------|-------------|
    | verbose | bool | No | False | Enable debug level logging |
    | quiet | bool | No | False | Suppress all output except errors |
    | log_file | Optional[Path] | No | None | Optional file path for log output |
    
    | Return Type | Description |
    |-------------|-------------|
    | logging.Logger | Configured logger instance |
    
    **Code location:** Lines 25-55
    
    ```python
    logger = setup_logger(verbose=True, log_file=Path("output.log"))
    ```
    """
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


def get_logger() -> logging.Logger:
    """
    Get the application logger.
    
    Returns the configured logger instance, creating a default
    one if not already set up.
    
    | Return Type | Description |
    |-------------|-------------|
    | logging.Logger | Logger instance |
    
    **Code location:** Lines 60-70
    """
    global _logger
    if _logger is None:
        _logger = setup_logger()
    return _logger
