"""
Web2EPUB - Convert web pages (HTML/MHTML) to EPUB files

This package provides functionality to convert web pages saved as HTML or MHTML
into well-structured EPUB files with original wording, images, metadata, and
clean formatting.
"""

__version__ = "0.1.0"
__author__ = "Web2EPUB Contributors"

from web2epub.core import Converter
from web2epub.epub import EPUBBuilder

__all__ = ["Converter", "EPUBBuilder", "__version__"]
