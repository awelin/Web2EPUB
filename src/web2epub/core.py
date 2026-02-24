"""
Core converter for HTML/MHTML to EPUB

Handles parsing of HTML and MHTML files, extracting content,
images, metadata, and preparing data for EPUB generation.
"""

import base64
import email
import mimetypes
import quopri
import re
import uuid
from dataclasses import dataclass, field
from email import policy
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup, NavigableString, Tag

from web2epub.logger import get_logger

logger = get_logger()


@dataclass
class ExtractedImage:
    """
    Represents an image extracted from HTML/MHTML content.
    
    | Field | Type | Description |
    |-------|------|-------------|
    | id | str | Unique identifier for the image |
    | data | bytes | Raw image data |
    | mime_type | str | MIME type of the image |
    | original_url | Optional[str] | Original source URL if available |
    """
    id: str
    data: bytes
    mime_type: str
    original_url: Optional[str] = None


@dataclass
class ExtractedChapter:
    """
    Represents a chapter extracted from HTML content.
    
    | Field | Type | Description |
    |-------|------|-------------|
    | id | str | Unique chapter identifier |
    | title | str | Chapter title |
    | content | str | HTML content of the chapter |
    | order | int | Chapter order in the book |
    | level | int | Heading level (1 for h1, 2 for h2, etc.) |
    """
    id: str
    title: str
    content: str
    order: int
    level: int = 1


@dataclass
class BookMetadata:
    """
    EPUB book metadata.
    
    | Field | Type | Description |
    |-------|------|-------------|
    | title | str | Book title |
    | author | Optional[str] | Book author |
    | language | str | Language code (default: en) |
    | description | Optional[str] | Book description |
    | publisher | Optional[str] | Publisher name |
    | date | Optional[str] | Publication date |
    | identifier | str | Unique book identifier |
    """
    title: str = "Untitled"
    author: Optional[str] = None
    language: str = "en"
    description: Optional[str] = None
    publisher: Optional[str] = None
    date: Optional[str] = None
    identifier: str = field(default_factory=lambda: str(uuid.uuid4()))


class Converter:
    """
    Main converter class for transforming HTML/MHTML to EPUB-ready content.
    
    Parses HTML/MHTML files, extracts chapters, images, and metadata,
    preparing structured data for EPUB generation.
    
    ## Usage Example
    
    ```python
    converter = Converter()
    metadata, chapters, images = converter.convert("input.html")
    epub = EPUBBuilder(metadata, chapters, images)
    epub.write("output.epub")
    ```
    """

    # Common HTML elements to remove during cleaning
    REMOVE_TAGS = ["script", "style", "nav", "footer", "header", "aside", "iframe", "noscript"]
    
    # Tags that should be preserved as block elements
    BLOCK_TAGS = ["p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "pre"]
    
    # Supported image types
    IMAGE_TYPES = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/gif": ".gif",
        "image/svg+xml": ".svg",
        "image/webp": ".webp",
    }

    def __init__(self):
        """Initialize the converter."""
        self._images: Dict[str, ExtractedImage] = {}
        self._base_url: Optional[str] = None
        self._image_url_map: Dict[str, str] = {}  # URL -> local filename mapping

    def convert(
        self,
        input_path: Path,
        base_url: Optional[str] = None,
    ) -> Tuple[BookMetadata, List[ExtractedChapter], Dict[str, ExtractedImage]]:
        """
        Convert HTML/MHTML file to EPUB-ready content.
        
        Main entry point that detects file type and processes accordingly.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | input_path | Path | Yes | - | Path to HTML/MHTML file |
        | base_url | Optional[str] | No | None | Base URL for resolving relative links |
        
        | Return Type | Description |
        |-------------|-------------|
        | Tuple[BookMetadata, List[ExtractedChapter], Dict[str, ExtractedImage]] | Metadata, chapters, and images |
        
        **Code location:** Lines 130-170
        """
        logger.info(f"Converting: {input_path}")
        
        # Reset state
        self._images = {}
        self._image_url_map = {}
        
        # Read file content
        content = input_path.read_text(encoding="utf-8")
        
        # Determine file type and parse
        is_mhtml = self._is_mhtml(content)
        if is_mhtml:
            logger.debug("Detected MHTML format")
            self._base_url = base_url or self._extract_mhtml_base(content)
            soup = self._parse_mhtml(content)
        else:
            logger.debug("Detected HTML format")
            self._base_url = base_url or str(input_path.parent)
            soup = self._parse_html(content)
        
        # Extract images FIRST and build URL mapping
        images = self._extract_images(soup, content if is_mhtml else None)
        self._images = images
        
        # Update HTML to use local image references
        self._remap_image_urls(soup)
        
        # Extract components
        metadata = self._extract_metadata(soup, input_path.stem)
        chapters = self._extract_chapters(soup)
        
        logger.info(f"Extracted {len(chapters)} chapters and {len(images)} images")
        
        return metadata, chapters, images

    def _remap_image_urls(self, soup: BeautifulSoup) -> None:
        """
        Replace remote image URLs with local embedded images.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | soup | BeautifulSoup | Yes | - | Parsed HTML to update |
        
        **Code location:** Lines 158-185
        """
        # Build a mapping of URLs to local image IDs
        url_to_local = {}
        for img_id, image in self._images.items():
            if image.original_url:
                url_to_local[image.original_url] = img_id
            # Also map cid: URLs
            if image.original_url and image.original_url.startswith('cid:'):
                url_to_local[image.original_url] = img_id
        
        # Find all img tags and update src
        for img in soup.find_all('img'):
            src = img.get('src') or img.get('data-src')
            if not src:
                continue
            
            # Try to find a matching local image
            matched_id = None
            
            # Check exact match
            if src in url_to_local:
                matched_id = url_to_local[src]
            # Check without fragment
            elif '#' in src:
                src_base = src.split('#')[0]
                for url, img_id in url_to_local.items():
                    if url.split('#')[0] == src_base:
                        matched_id = img_id
                        break
            
            if matched_id:
                # Get the extension for this image
                ext = self.IMAGE_TYPES.get(self._images[matched_id].mime_type, '.png')
                local_path = f"images/img{matched_id[:8]}{ext}"
                img['src'] = local_path
                logger.debug(f"Remapped image: {src} -> {local_path}")

    def _is_mhtml(self, content: str) -> bool:
        """
        Check if content is MHTML format.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | content | str | Yes | - | Content to check |
        
        | Return Type | Description |
        |-------------|-------------|
        | bool | True if MHTML format |
        
        **Code location:** Lines 175-185
        """
        return "MIME-Version:" in content or "Content-Type: multipart/related" in content

    def _parse_html(self, content: str) -> BeautifulSoup:
        """
        Parse HTML content with BeautifulSoup.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | content | str | Yes | - | HTML content to parse |
        
        | Return Type | Description |
        |-------------|-------------|
        | BeautifulSoup | Parsed HTML document |
        
        **Code location:** Lines 190-200
        """
        return BeautifulSoup(content, "lxml")

    def _parse_mhtml(self, content: str) -> BeautifulSoup:
        """
        Parse MHTML content and extract HTML part.
        
        Handles quoted-printable encoding and other content transfer encodings.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | content | str | Yes | - | MHTML content to parse |
        
        | Return Type | Description |
        |-------------|-------------|
        | BeautifulSoup | Parsed HTML from MHTML |
        
        **Code location:** Lines 205-290
        """
        # Try using email parser for proper MHTML parsing
        try:
            # Convert string to bytes then parse
            msg = email.message_from_string(content, policy=policy.default)
            
            # Walk through multipart message to find HTML
            if msg.is_multipart():
                for part in msg.walk():
                    content_type = part.get_content_type()
                    if content_type == "text/html":
                        # Get the decoded content - this handles encoding automatically
                        payload = part.get_payload(decode=True)
                        if payload:
                            # Try UTF-8 first, then fallback
                            try:
                                html_content = payload.decode('utf-8')
                            except UnicodeDecodeError:
                                html_content = payload.decode('latin-1', errors='replace')
                        else:
                            html_content = part.get_content()
                        return self._parse_html(html_content)
            else:
                # Not multipart - get content directly
                payload = msg.get_payload(decode=True)
                if payload:
                    try:
                        html_content = payload.decode('utf-8')
                    except UnicodeDecodeError:
                        html_content = payload.decode('latin-1', errors='replace')
                else:
                    html_content = msg.get_content()
                return self._parse_html(html_content)
        except Exception as e:
            logger.warning(f"Email parser failed: {e}, trying simple parser")
        
        # Fallback: Simple MHTML parser - extract HTML part
        boundary_match = re.search(r'boundary="([^"]+)"', content)
        if boundary_match:
            boundary = boundary_match.group(1)
        else:
            boundary_match = re.search(r'boundary=(\S+)', content)
            boundary = boundary_match.group(1) if boundary_match else None
        
        if not boundary:
            logger.warning("No boundary found in MHTML, attempting to parse as HTML")
            return self._parse_html(content)
        
        # Split by boundary
        parts = content.split(f"--{boundary}")
        
        for part in parts:
            # Check if this part contains HTML
            first_lines = part.split('\n')[:10]
            first_block = '\n'.join(first_lines)
            
            if 'text/html' in first_block:
                # Find the body (after double newline)
                body_start = part.find('\n\n')
                if body_start != -1:
                    body = part[body_start + 4:]
                    
                    # Check for encoding
                    encoding = None
                    if 'Content-Transfer-Encoding: quoted-printable' in first_block:
                        encoding = 'quoted-printable'
                    elif 'Content-Transfer-Encoding: base64' in first_block:
                        encoding = 'base64'
                    
                    # Decode if needed
                    if encoding == 'quoted-printable':
                        # Decode quoted-printable to bytes first
                        decoded_bytes = quopri.decodestring(body.encode('utf-8'))
                        # Then decode to string with proper encoding
                        html_content = decoded_bytes.decode('utf-8', errors='replace')
                    elif encoding == 'base64':
                        html_content = base64.b64decode(body).decode('utf-8', errors='replace')
                    else:
                        html_content = body
                    
                    return self._parse_html(html_content)
        
        return self._parse_html(content)

    def _extract_mhtml_base(self, content: str) -> Optional[str]:
        """
        Extract base URL from MHTML headers.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | content | str | Yes | - | MHTML content |
        
        | Return Type | Description |
        |-------------|-------------|
        | Optional[str] | Base URL if found |
        
        **Code location:** Lines 295-315
        """
        # Look for Content-Location header
        match = re.search(r'Content-Location:\s*(\S+)', content)
        if match:
            url = match.group(1)
            # Remove trailing boundary markers
            url = url.strip()
            return url
        
        # Look for Subject as fallback title
        match = re.search(r'Subject:\s*(.+)', content)
        if match:
            return match.group(1).strip()
        
        return None

    def _extract_metadata(
        self,
        soup: BeautifulSoup,
        default_title: str,
    ) -> BookMetadata:
        """
        Extract metadata from HTML document.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | soup | BeautifulSoup | Yes | - | Parsed HTML |
        | default_title | str | Yes | - | Default title if not found |
        
        | Return Type | Description |
        |-------------|-------------|
        | BookMetadata | Extracted metadata |
        
        **Code location:** Lines 320-365
        """
        metadata = BookMetadata(title=default_title)
        
        # Extract title
        title_tag = soup.find("title")
        if title_tag:
            metadata.title = title_tag.get_text(strip=True)
        
        # Extract from meta tags
        for meta in soup.find_all("meta"):
            name = meta.get("name", "").lower()
            property_name = meta.get("property", "").lower()
            content_val = meta.get("content", "")
            
            if name in ("author", "creator") or property_name == "author":
                metadata.author = content_val
            elif name == "description" or property_name == "og:description":
                metadata.description = content_val
            elif name == "publisher" or property_name == "og:site_name":
                metadata.publisher = content_val
            elif name in ("date", "published", "modified"):
                metadata.date = content_val
        
        return metadata

    def _extract_chapters(self, soup: BeautifulSoup) -> List[ExtractedChapter]:
        """
        Extract chapters from HTML document.
        
        Creates a hierarchical table of contents based on heading levels (h1 > h2 > h3).
        Each chapter contains content between its heading and the next heading at the same or higher level.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | soup | BeautifulSoup | Yes | - | Parsed HTML |
        
        | Return Type | Description |
        |-------------|-------------|
        | List[ExtractedChapter] | List of extracted chapters |
        
        **Code location:** Lines 430-550
        """
        chapters: List[ExtractedChapter] = []
        
        # Remove unwanted elements
        for tag in self.REMOVE_TAGS:
            for element in soup.find_all(tag):
                element.decompose()
        
        # Remove script and style tags that might contain duplicate content
        for tag in soup(['script', 'style', 'nav', 'header', 'footer', 'aside']):
            tag.decompose()
        
        # Try to find main content area
        content = (
            soup.find("article") or
            soup.find("main") or
            soup.find("div", class_=re.compile(r"content|article|post|body", re.I)) or
            soup.find("body")
        )
        
        if not content:
            content = soup
        
        # Find all headings with their hierarchy level
        heading_levels = {'h1': 1, 'h2': 2, 'h3': 3, 'h4': 4, 'h5': 5, 'h6': 6}
        
        # Get the page title to identify and skip it
        page_title = None
        title_tag = soup.find("title")
        if title_tag:
            page_title = title_tag.get_text(strip=True)
        
        # Collect all headings in order, skip page title heading
        all_headings = []
        for tag in content.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
            level = heading_levels.get(tag.name, 6)
            text = tag.get_text(strip=True)
            # Skip if this is the page title (likely just the site name)
            if text and page_title and text.startswith(page_title[:20]):
                continue
            if text:  # Only include non-empty headings
                all_headings.append({'element': tag, 'level': level, 'text': text})
        
        if not all_headings:
            # No headings - use entire content as single chapter
            title_tag = soup.find("title")
            chapter_title = title_tag.get_text(strip=True) if title_tag else "Content"
            body = soup.find("body") or soup
            chapters.append(ExtractedChapter(
                id=str(uuid.uuid4()),
                title=chapter_title,
                content=str(body),
                order=0,
                level=1,
            ))
            return chapters
        
        # Find the minimum heading level (typically h2 in main content)
        min_level = min(h['level'] for h in all_headings)
        
        # Process only top-level headings (the ones at minimum level)
        # Skip sub-headings to avoid duplication
        for i, heading_info in enumerate(all_headings):
            level = heading_info['level']
            # Only process top-level headings (those at minimum level)
            if level > min_level:
                continue
            
            heading = heading_info['element']
            title = heading_info['text']
            
            # Find the next heading at the same level
            next_heading = None
            for j in range(i + 1, len(all_headings)):
                if all_headings[j]['level'] == level:
                    next_heading = all_headings[j]['element']
                    break
            
            # Extract content between this heading and the next at same level
            content_parts = []
            current = heading.next_sibling
            
            while current:
                # Stop if we hit another heading at the same level (next chapter)
                # Continue past sub-headings to include subsections in chapter content
                if hasattr(current, 'name') and current.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                    current_level = heading_levels.get(current.name, 6)
                    if current_level == level:
                        break
                
                # Include meaningful content
                if hasattr(current, 'get_text'):
                    text = current.get_text(strip=True)
                    if text and len(text) > 20:
                        content_parts.append(str(current))
                
                current = getattr(current, 'next_sibling', None)
            
            # Only create chapter if there's substantial content
            if content_parts:
                # Convert span tags to p tags for cleaner paragraph structure
                chapter_html = '\n'.join(content_parts)
                chapter_html = chapter_html.replace('<span', '<p').replace('</span>', '</p>')
                
                if title not in chapter_html[:100] or len(chapter_html) > 200:
                    chapters.append(ExtractedChapter(
                        id=str(uuid.uuid4()),
                        title=title,
                        content=chapter_html,
                        order=len(chapters),
                        level=level,
                    ))
        
        return chapters

    def _clean_content(self, elements: List[Tag]) -> str:
        """
        Clean and normalize HTML content.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | elements | List[Tag] | Yes | - | HTML elements to clean |
        
        | Return Type | Description |
        |-------------|-------------|
        | str | Cleaned HTML content |
        
        **Code location:** Lines 530-555
        """
        result = []
        
        for element in elements:
            # Get text content for filtering
            text = element.get_text(strip=True)
            
            # Skip empty or very short elements
            if not text or len(text) < 10:
                continue
            
            # Get the HTML
            html = str(element)
            
            # Clean up excessive whitespace but preserve some structure
            html = re.sub(r'\s+', ' ', html)
            html = re.sub(r'>\s+<', '><', html)
            
            result.append(html)
        
        return "\n\n".join(result)

    def _extract_images(
        self,
        soup: BeautifulSoup,
        mhtml_content: Optional[str] = None,
    ) -> Dict[str, ExtractedImage]:
        """
        Extract images from HTML/MHTML content.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | soup | BeautifulSoup | Yes | - | Parsed HTML |
        | mhtml_content | Optional[str] | No | None | Original MHTML for embedded extraction |
        
        | Return Type | Description |
        |-------------|-------------|
        | Dict[str, ExtractedImage] | Dictionary of extracted images by ID |
        
        **Code location:** Lines 495-570
        """
        images: Dict[str, ExtractedImage] = {}
        
        # Find all img tags
        for img in soup.find_all("img"):
            src = img.get("src") or img.get("data-src")
            if not src:
                continue
            
            # Handle data URLs
            if src.startswith("data:"):
                image = self._parse_data_url(src)
                if image:
                    images[image.id] = image
                continue
            
            # Handle cid: URLs (embedded images in MHTML)
            if src.startswith("cid:"):
                cid = src[4:]  # Remove 'cid:' prefix
                # Try to find matching image in MHTML
                if mhtml_content:
                    images.update(self._extract_mhtml_images_by_cid(mhtml_content, cid))
                continue
            
            # Handle relative URLs with base_url
            if self._base_url and not src.startswith(("http://", "https://")):
                src = urljoin(self._base_url, src)
            
            # For local files, we can't really download - skip
            if src.startswith("file://") or not src.startswith(("http://", "https://")):
                continue
            
            # For remote URLs, we'd need to download - for now skip
            logger.debug(f"Skipping remote image: {src}")
        
        # Extract embedded images from MHTML if provided
        if mhtml_content:
            images.update(self._extract_mhtml_images(mhtml_content))
        
        return images

    def _parse_data_url(self, data_url: str) -> Optional[ExtractedImage]:
        """
        Parse data URL into ExtractedImage.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | data_url | str | Yes | - | Data URL string |
        
        | Return Type | Description |
        |-------------|-------------|
        | Optional[ExtractedImage] | Extracted image or None |
        
        **Code location:** Lines 575-605
        """
        try:
            # Parse data URL
            header, _, data = data_url.partition(",")
            
            # Extract MIME type
            mime_match = re.match(r'data:([^;]+)', header)
            mime_type = mime_match.group(1) if mime_match else "image/png"
            
            # Decode base64 data
            image_data = base64.b64decode(data)
            
            # Generate unique ID
            img_id = str(uuid.uuid4())
            
            return ExtractedImage(
                id=img_id,
                data=image_data,
                mime_type=mime_type,
            )
        except Exception as e:
            logger.warning(f"Failed to parse data URL: {e}")
            return None

    def _extract_mhtml_images(self, content: str) -> Dict[str, ExtractedImage]:
        """
        Extract embedded images from MHTML content.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | content | str | Yes | - | MHTML content |
        
        | Return Type | Description |
        |-------------|-------------|
        | Dict[str, ExtractedImage] | Dictionary of extracted images |
        
        **Code location:** Lines 645-700
        """
        images: Dict[str, ExtractedImage] = {}
        
        # Use email parser for better MHTML parsing
        try:
            msg = email.message_from_string(content, policy=policy.default)
            
            if msg.is_multipart():
                for part in msg.walk():
                    content_type = part.get_content_type()
                    if content_type.startswith('image/'):
                        # Get Content-ID and Content-Location
                        content_id = part.get('Content-ID', '')
                        if content_id:
                            content_id = content_id.strip('<>')
                        
                        content_location = part.get('Content-Location', '')
                        
                        # Get the image data
                        image_data = part.get_payload(decode=True)
                        if not image_data:
                            # Try get_content() as fallback
                            image_data = part.get_content()
                            if isinstance(image_data, str):
                                try:
                                    image_data = base64.b64decode(image_data)
                                except Exception:
                                    continue
                        
                        # Determine MIME type
                        img_mime = content_type
                        
                        img_id = str(uuid.uuid4())
                        
                        # Use Content-Location as original_url if available
                        original_url = content_location if content_location else None
                        if not original_url and content_id:
                            original_url = f"cid:{content_id}"
                        
                        images[img_id] = ExtractedImage(
                            id=img_id,
                            data=image_data,
                            mime_type=img_mime,
                            original_url=original_url,
                        )
        except Exception as e:
            logger.warning(f"Email parser for images failed: {e}")
        
        return images
    
    def _extract_mhtml_images_by_cid(self, content: str, cid: str) -> Dict[str, ExtractedImage]:
        """
        Extract specific image by Content-ID from MHTML.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | content | str | Yes | - | MHTML content |
        | cid | str | Yes | - | Content-ID to find |
        
        | Return Type | Description |
        |-------------|-------------|
        | Dict[str, ExtractedImage] | Dictionary with matching image |
        
        **Code location:** Lines 685-720
        """
        images: Dict[str, ExtractedImage] = {}
        
        try:
            msg = email.message_from_string(content, policy=policy.default)
            
            if msg.is_multipart():
                for part in msg.walk():
                    content_id = part.get('Content-ID', '')
                    if content_id:
                        content_id = content_id.strip('<>')
                    
                    if content_id == cid:
                        content_type = part.get_content_type()
                        if content_type.startswith('image/'):
                            image_data = part.get_content()
                            if isinstance(image_data, str):
                                try:
                                    image_data = base64.b64decode(image_data)
                                except Exception:
                                    continue
                            
                            img_id = str(uuid.uuid4())
                            
                            images[img_id] = ExtractedImage(
                                id=img_id,
                                data=image_data,
                                mime_type=content_type,
                                original_url=f"cid:{cid}",
                            )
                        break
        except Exception as e:
            logger.warning(f"Failed to extract image by CID: {e}")
        
        return images
