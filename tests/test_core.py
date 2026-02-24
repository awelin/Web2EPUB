"""
Tests for the core converter module.
"""

import pytest
from pathlib import Path

from web2epub.core import (
    BookMetadata,
    Converter,
    ExtractedChapter,
    ExtractedImage,
)


class TestConverter:
    """Test cases for the Converter class."""
    
    def test_converter_initialization(self):
        """Test converter can be initialized."""
        converter = Converter()
        assert converter is not None
        assert converter._images == {}
        assert converter._base_url is None
    
    def test_parse_simple_html(self, tmp_path):
        """Test parsing of simple HTML content."""
        html_content = """<!DOCTYPE html>
<html>
<head>
    <title>Test Page</title>
</head>
<body>
    <h1>Hello World</h1>
    <p>This is a test paragraph.</p>
</body>
</html>"""
        
        # Write to temp file
        test_file = tmp_path / "test.html"
        test_file.write_text(html_content)
        
        # Convert
        converter = Converter()
        metadata, chapters, images = converter.convert(test_file)
        
        # Verify
        assert isinstance(metadata, BookMetadata)
        assert metadata.title == "Test Page"
        assert len(chapters) >= 1
        assert isinstance(images, dict)
    
    def test_extract_metadata_from_title(self, tmp_path):
        """Test metadata extraction from HTML title."""
        html_content = """<!DOCTYPE html>
<html>
<head>
    <title>My Book Title</title>
    <meta name="author" content="Test Author">
    <meta name="description" content="A test description">
</head>
<body>
    <h1>Chapter 1</h1>
    <p>Content here</p>
</body>
</html>"""
        
        test_file = tmp_path / "test.html"
        test_file.write_text(html_content)
        
        converter = Converter()
        metadata, _, _ = converter.convert(test_file)
        
        assert metadata.title == "My Book Title"
        assert metadata.author == "Test Author"
        assert metadata.description == "A test description"
    
    def test_extract_chapters_from_headings(self, tmp_path):
        """Test chapter extraction based on headings."""
        html_content = """<!DOCTYPE html>
<html>
<head><title>Test</title></head>
<body>
    <article>
        <h1>Chapter One</h1>
        <p>First chapter content.</p>
        <h1>Chapter Two</h1>
        <p>Second chapter content.</p>
    </article>
</body>
</html>"""
        
        test_file = tmp_path / "test.html"
        test_file.write_text(html_content)
        
        converter = Converter()
        _, chapters, _ = converter.convert(test_file)
        
        assert len(chapters) == 2
        assert chapters[0].title == "Chapter One"
        assert chapters[1].title == "Chapter Two"
    
    def test_extract_data_url_images(self, tmp_path):
        """Test extraction of base64 encoded images."""
        # Simple 1x1 transparent PNG in base64
        html_content = """<!DOCTYPE html>
<html>
<head><title>Test</title></head>
<body>
    <img src="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==">
</body>
</html>"""
        
        test_file = tmp_path / "test.html"
        test_file.write_text(html_content)
        
        converter = Converter()
        _, _, images = converter.convert(test_file)
        
        assert len(images) >= 1
        
        # Check we got image data
        img = list(images.values())[0]
        assert isinstance(img, ExtractedImage)
        assert img.mime_type == "image/png"
        assert len(img.data) > 0
    
    def test_is_mhtml_detection(self):
        """Test MHTML format detection."""
        converter = Converter()
        
        # MHTML should be detected
        mhtml_content = """MIME-Version: 1.0
Content-Type: multipart/related; boundary="boundary"

--boundary
Content-Type: text/html

<html><body>Test</body></html>

--boundary--"""
        
        assert converter._is_mhtml(mhtml_content) is True
        
        # Regular HTML should not be detected as MHTML
        html_content = "<html><body>Test</body></html>"
        assert converter._is_mhtml(html_content) is False
    
    def test_clean_content(self, tmp_path):
        """Test content cleaning."""
        html_content = """<!DOCTYPE html>
<html>
<head><title>Test</title></head>
<body>
    <div>
        <p>First   paragraph   with   extra   spaces</p>
        <script>alert('bad');</script>
        <p>Good paragraph.</p>
    </div>
</body>
</html>"""
        
        test_file = tmp_path / "test.html"
        test_file.write_text(html_content)
        
        converter = Converter()
        _, chapters, _ = converter.convert(test_file)
        
        # Check script was removed
        assert "<script>" not in chapters[0].content


class TestBookMetadata:
    """Test cases for BookMetadata dataclass."""
    
    def test_default_metadata(self):
        """Test default metadata values."""
        metadata = BookMetadata()
        
        assert metadata.title == "Untitled"
        assert metadata.author is None
        assert metadata.language == "en"
        assert metadata.description is None
        assert metadata.identifier is not None
    
    def test_custom_metadata(self):
        """Test custom metadata values."""
        metadata = BookMetadata(
            title="My Book",
            author="John Doe",
            language="en",
            description="A test book",
            publisher="Test Publisher",
            date="2024-01-01",
            identifier="test-id-123",
        )
        
        assert metadata.title == "My Book"
        assert metadata.author == "John Doe"
        assert metadata.language == "en"
        assert metadata.description == "A test book"
        assert metadata.publisher == "Test Publisher"
        assert metadata.date == "2024-01-01"
        assert metadata.identifier == "test-id-123"


class TestExtractedChapter:
    """Test cases for ExtractedChapter dataclass."""
    
    def test_chapter_creation(self):
        """Test chapter creation."""
        chapter = ExtractedChapter(
            id="test-id",
            title="Test Chapter",
            content="<p>Test content</p>",
            order=1,
        )
        
        assert chapter.id == "test-id"
        assert chapter.title == "Test Chapter"
        assert chapter.content == "<p>Test content</p>"
        assert chapter.order == 1


class TestExtractedImage:
    """Test cases for ExtractedImage dataclass."""
    
    def test_image_creation(self):
        """Test image creation."""
        image = ExtractedImage(
            id="img-1",
            data=b"test image data",
            mime_type="image/png",
            original_url="http://example.com/image.png",
        )
        
        assert image.id == "img-1"
        assert image.data == b"test image data"
        assert image.mime_type == "image/png"
        assert image.original_url == "http://example.com/image.png"
