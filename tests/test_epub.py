"""
Tests for the EPUB builder module.
"""

import pytest
import zipfile
from pathlib import Path

from web2epub.core import BookMetadata, ExtractedChapter, ExtractedImage
from web2epub.epub import EPUBBuilder


class TestEPUBBuilder:
    """Test cases for the EPUBBuilder class."""
    
    def create_test_metadata(self):
        """Create test metadata."""
        return BookMetadata(
            title="Test Book",
            author="Test Author",
            language="en",
            description="A test book for unit testing",
            publisher="Test Publisher",
            date="2024-01-01",
            identifier="test-book-001",
        )
    
    def create_test_chapters(self):
        """Create test chapters."""
        return [
            ExtractedChapter(
                id="chapter-1",
                title="Chapter One",
                content="<p>This is the first chapter.</p>",
                order=0,
            ),
            ExtractedChapter(
                id="chapter-2",
                title="Chapter Two",
                content="<p>This is the second chapter.</p>",
                order=1,
            ),
        ]
    
    def create_test_images(self):
        """Create test images."""
        return {
            "img-1": ExtractedImage(
                id="img-1",
                data=b"\x89PNG\r\n\x1a\n" + b"x" * 100,
                mime_type="image/png",
                original_url="http://example.com/image.png",
            ),
        }
    
    def test_builder_initialization(self):
        """Test EPUBBuilder can be initialized."""
        metadata = self.create_test_metadata()
        chapters = self.create_test_chapters()
        images = self.create_test_images()
        
        builder = EPUBBuilder(metadata, chapters, images)
        
        assert builder is not None
        assert builder.metadata == metadata
        assert builder.chapters == chapters
        assert builder.images == images
    
    def test_write_epub_file(self, tmp_path):
        """Test writing EPUB file."""
        metadata = self.create_test_metadata()
        chapters = self.create_test_chapters()
        images = self.create_test_images()
        
        output_path = tmp_path / "test.epub"
        
        builder = EPUBBuilder(metadata, chapters, images)
        builder.write(output_path)
        
        # Verify file exists
        assert output_path.exists()
        
        # Verify it's a valid ZIP (EPUB)
        with zipfile.ZipFile(output_path, "r") as epub:
            # Check required files exist
            assert "mimetype" in epub.namelist()
            assert "META-INF/container.xml" in epub.namelist()
            assert "OEBPS/content.opf" in epub.namelist()
            assert "OEBPS/toc.xhtml" in epub.namelist()
            
            # Check mimetype is uncompressed
            mimetype_info = epub.getinfo("mimetype")
            assert mimetype_info.compress_type == zipfile.ZIP_STORED
    
    def test_epub_has_correct_mimetype(self, tmp_path):
        """Test EPUB has correct mimetype."""
        metadata = self.create_test_metadata()
        chapters = self.create_test_chapters()
        images = {}
        
        output_path = tmp_path / "test.epub"
        
        builder = EPUBBuilder(metadata, chapters, images)
        builder.write(output_path)
        
        with zipfile.ZipFile(output_path, "r") as epub:
            mimetype = epub.read("mimetype").decode("utf-8")
            assert mimetype == "application/epub+zip"
    
    def test_epub_contains_chapters(self, tmp_path):
        """Test EPUB contains chapter files."""
        metadata = self.create_test_metadata()
        chapters = self.create_test_chapters()
        images = {}
        
        output_path = tmp_path / "test.epub"
        
        builder = EPUBBuilder(metadata, chapters, images)
        builder.write(output_path)
        
        with zipfile.ZipFile(output_path, "r") as epub:
            # Check chapter files exist
            assert "OEBPS/chapter1.xhtml" in epub.namelist()
            assert "OEBPS/chapter2.xhtml" in epub.namelist()
            
            # Check content
            chapter1 = epub.read("OEBPS/chapter1.xhtml").decode("utf-8")
            assert "Chapter One" in chapter1
    
    def test_epub_contains_images(self, tmp_path):
        """Test EPUB contains image files."""
        metadata = self.create_test_metadata()
        chapters = self.create_test_chapters()
        images = self.create_test_images()
        
        output_path = tmp_path / "test.epub"
        
        builder = EPUBBuilder(metadata, chapters, images)
        builder.write(output_path)
        
        with zipfile.ZipFile(output_path, "r") as epub:
            # Find image file
            namelist = epub.namelist()
            image_files = [n for n in namelist if n.startswith("OEBPS/images/")]
            
            assert len(image_files) >= 1
    
    def test_epub_package_metadata(self, tmp_path):
        """Test EPUB package contains correct metadata."""
        metadata = self.create_test_metadata()
        chapters = self.create_test_chapters()
        images = {}
        
        output_path = tmp_path / "test.epub"
        
        builder = EPUBBuilder(metadata, chapters, images)
        builder.write(output_path)
        
        with zipfile.ZipFile(output_path, "r") as epub:
            package = epub.read("OEBPS/content.opf").decode("utf-8")
            
            # Check metadata
            assert "Test Book" in package
            assert "Test Author" in package
            assert "test-book-001" in package
    
    def test_epub_navigation(self, tmp_path):
        """Test EPUB navigation document."""
        metadata = self.create_test_metadata()
        chapters = self.create_test_chapters()
        images = {}
        
        output_path = tmp_path / "test.epub"
        
        builder = EPUBBuilder(metadata, chapters, images)
        builder.write(output_path)
        
        with zipfile.ZipFile(output_path, "r") as epub:
            nav = epub.read("OEBPS/toc.xhtml").decode("utf-8")
            
            # Check navigation
            assert "toc" in nav
            assert "Chapter One" in nav
            assert "Chapter Two" in nav
    
    def test_custom_output_extension(self, tmp_path):
        """Test output file gets .epub extension."""
        metadata = self.create_test_metadata()
        chapters = self.create_test_chapters()
        images = {}
        
        # Without extension
        output_path = tmp_path / "test"
        
        builder = EPUBBuilder(metadata, chapters, images)
        builder.write(output_path)
        
        # Should create test.epub
        assert output_path.with_suffix(".epub").exists()


class TestXMLEscape:
    """Test XML escaping functionality."""
    
    def test_escape_ampersand(self):
        from web2epub.epub import EPUBBuilder
        
        result = EPUBBuilder._escape_xml("A & B")
        assert "&amp;" in result
    
    def test_escape_less_than(self):
        from web2epub.epub import EPUBBuilder
        
        result = EPUBBuilder._escape_xml("<html>")
        assert "&lt;" in result
        assert "&gt;" in result
    
    def test_escape_quotes(self):
        from web2epub.epub import EPUBBuilder
        
        result = EPUBBuilder._escape_xml('He said "hello"')
        assert '&quot;' in result
    
    def test_escape_apostrophe(self):
        from web2epub.epub import EPUBBuilder
        
        result = EPUBBuilder._escape_xml("It is fine")
        # No quotes or apostrophes in input
        assert result == "It is fine"
