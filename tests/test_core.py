import pytest
from pathlib import Path
from web2epub.core import Converter, ExtractedChapter, ExtractedImage, BookMetadata


class TestConverter:
    """Tests for the Converter class."""

    def test_simple_html_conversion(self, tmp_path):
        """Test basic HTML to chapter conversion."""
        html_content = """<!DOCTYPE html>
<html>
<head><title>Test Page</title></head>
<body>
    <h1>Hello World</h1>
    <p>This is a test paragraph.</p>
</body>
</html>"""

        test_file = tmp_path / "test.html"
        test_file.write_text(html_content)

        converter = Converter()
        metadata, chapters, images = converter.convert(test_file)

        assert metadata.title == "Test Page"
        assert len(chapters) == 1
        assert "Hello World" in chapters[0].content
        assert len(images) == 0

    def test_extract_all_content_mode(self, tmp_path):
        """Test ALL-CONTENT extraction extracts everything visible."""
        html_content = """<!DOCTYPE html>
<html>
<head><title>Full Page</title></head>
<body>
    <nav>Navigation menu</nav>
    <header>Site header</header>
    <main>
        <article>
            <h1>Main Article</h1>
            <p>Article content here.</p>
        </article>
    </main>
    <footer>Site footer</footer>
</body>
</html>"""

        test_file = tmp_path / "test.html"
        test_file.write_text(html_content)

        converter = Converter()
        _, chapters, _ = converter.convert(test_file)

        # Single chapter with ALL visible content
        assert len(chapters) == 1
        # Main content is included
        assert "Main Article" in chapters[0].content
        assert "Article content here" in chapters[0].content

    def test_remove_script_and_style_tags(self, tmp_path):
        """Test that script and style tags are removed."""
        html_content = """<!DOCTYPE html>
<html>
<head>
    <title>Test</title>
    <style>.hidden { display: none; }</style>
</head>
<body>
    <script>console.log('test');</script>
    <p>Visible text</p>
    <script>alert('hidden');</script>
</body>
</html>"""

        test_file = tmp_path / "test.html"
        test_file.write_text(html_content)

        converter = Converter()
        _, chapters, _ = converter.convert(test_file)

        assert "Visible text" in chapters[0].content
        # Script content should not be in output
        assert "console.log" not in chapters[0].content
        assert "alert" not in chapters[0].content

    def test_extract_chapters_from_headings(self, tmp_path):
        """Test that ALL-CONTENT extraction creates single chapter with TOC entries from headings."""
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

        # ALL-CONTENT mode: single chapter with ALL content + TOC entries
        assert len(chapters) == 1
        # TOC entries extracted from headings
        assert len(chapters[0].toc_entries) == 2
        assert chapters[0].toc_entries[0]['title'] == "Chapter One"
        assert chapters[0].toc_entries[1]['title'] == "Chapter Two"
        # Content includes both headings (complete, no loss)
        assert "Chapter One" in chapters[0].content
        assert "Chapter Two" in chapters[0].content

    def test_extract_data_url_images(self, tmp_path):
        """Test extraction of base64 encoded images."""
        # Simple 1x1 transparent PNG in base64
        html_content = """<!DOCTYPE html>
<html>
<head><title>Images</title></head>
<body>
    <img src="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==">
    <p>Image above</p>
</body>
</html>"""

        test_file = tmp_path / "test.html"
        test_file.write_text(html_content)

        converter = Converter()
        _, chapters, images = converter.convert(test_file)

        assert len(chapters) == 1
        # Images is a dict with image IDs as keys
        assert len(images) == 1
        # Get the first image from dict
        first_image = list(images.values())[0]
        assert first_image.mime_type == "image/png"

    def test_mhtml_conversion(self, tmp_path):
        """Test MHTML file parsing."""
        mhtml_content = """MIME-Version: 1.0
Content-Type: multipart/related; boundary="boundary"

--boundary
Content-Type: text/html; charset="utf-8"

<!DOCTYPE html>
<html>
<head><title>MHTML Test</title></head>
<body>
    <h1>MHTML Content</h1>
    <p>Testing MHTML parsing.</p>
</body>
</html>

--boundary--
"""

        test_file = tmp_path / "test.mhtml"
        test_file.write_text(mhtml_content)

        converter = Converter()
        metadata, chapters, images = converter.convert(test_file)

        assert metadata.title == "MHTML Test"
        assert len(chapters) == 1
        assert "MHTML Content" in chapters[0].content

    def test_find_main_content(self, tmp_path):
        """Test finding main content area."""
        html_content = """<!DOCTYPE html>
<html>
<head><title>Main Test</title></head>
<body>
    <nav>Nav menu</nav>
    <main>
        <article>Main article content</article>
    </main>
    <aside>Sidebar</aside>
</body>
</html>"""

        test_file = tmp_path / "test.html"
        test_file.write_text(html_content)

        converter = Converter()
        _, chapters, _ = converter.convert(test_file)

        assert "Main article content" in chapters[0].content

    def test_fallback_to_body(self, tmp_path):
        """Test fallback when no main content found."""
        html_content = """<!DOCTYPE html>
<html>
<head><title>Body Test</title></head>
<body>
    <div>Just some content</div>
</body>
</html>"""

        test_file = tmp_path / "test.html"
        test_file.write_text(html_content)

        converter = Converter()
        _, chapters, _ = converter.convert(test_file)

        assert "Just some content" in chapters[0].content

    def test_hidden_elements_removed(self, tmp_path):
        """Test that hidden elements are removed."""
        html_content = """<!DOCTYPE html>
<html>
<head><title>Hidden</title></head>
<body>
    <p>Visible text</p>
    <p style="display:none">Hidden text</p>
    <p aria-hidden="true">ARIA hidden</p>
</body>
</html>"""

        test_file = tmp_path / "test.html"
        test_file.write_text(html_content)

        converter = Converter()
        _, chapters, _ = converter.convert(test_file)

        assert "Visible text" in chapters[0].content
        assert "Hidden text" not in chapters[0].content
        assert "ARIA hidden" not in chapters[0].content

    def test_br_and_hr_preserved(self, tmp_path):
        """Test that <br> and <hr> tags are preserved (they are visible)."""
        html_content = """<!DOCTYPE html>
<html>
<head><title>BR HR</title></head>
<body>
    <p>Line one<br>Line two</p>
    <hr>
    <p>After hr</p>
</body>
</html>"""

        test_file = tmp_path / "test.html"
        test_file.write_text(html_content)

        converter = Converter()
        _, chapters, _ = converter.convert(test_file)

        # br and hr should be preserved (BeautifulSoup normalizes to self-closing)
        assert "<br/>" in chapters[0].content
        assert "<hr/>" in chapters[0].content
