# core.py - HTML/MHTML Converter

> **Tip:** This documentation was generated following the `codebase-documentation-generator` skill.

## File Overview

Parses HTML and MHTML files, extracts chapters, images, and metadata for EPUB generation.

## Location
- Path: `src/web2epub/core.py`
- Lines: 1-771
- Purpose: Core conversion logic for HTML/MHTML to structured EPUB data

## Imports

| Import                | Why Used                                |
| --------------------- | --------------------------------------- |
| `base64`              | Decode base64-encoded images in MHTML   |
| `email`               | Parse MHTML format using email parser   |
| `mimetypes`           | Detect MIME types of images             |
| `quopri`              | Decode quoted-printable encoded content |
| `re`                  | Regex for MHTML boundary detection      |
| `uuid`                | Generate unique IDs for chapters/images |
| `BeautifulSoup`       | Parse and navigate HTML DOM             |
| `Path`                | File path operations                    |
| `urljoin`, `urlparse` | Resolve relative URLs                   |

---

## Classes

### ExtractedImage

**Lines:** 27-42

Represents an image extracted from HTML/MHTML content.

| Field        | Type          | Description                      |
| ------------ | ------------- | -------------------------------- |
| id           | str           | Unique identifier for the image  |
| data         | bytes         | Raw image data                   |
| mime_type    | str           | MIME type of the image           |
| original_url | Optional[str] | Original source URL if available |

```python
@dataclass
class ExtractedImage:
    id: str
    data: bytes
    mime_type: str
    original_url: Optional[str] = None
```

---

### ExtractedChapter

**Lines:** 45-60

Represents a chapter extracted from HTML content.

| Field   | Type | Description                 |
| ------- | ---- | --------------------------- |
| id      | str  | Unique chapter identifier   |
| title   | str  | Chapter title               |
| content | str  | HTML content of the chapter |
| order   | int  | Chapter order in the book   |

```python
@dataclass
class ExtractedChapter:
    id: str
    title: str
    content: str
    order: int
```

---

### BookMetadata

**Lines:** 63-84

EPUB book metadata.

| Field       | Type          | Default    | Description            |
| ----------- | ------------- | ---------- | ---------------------- |
| title       | str           | "Untitled" | Book title             |
| author      | Optional[str] | None       | Book author            |
| language    | str           | "en"       | Language code          |
| description | Optional[str] | None       | Book description       |
| publisher   | Optional[str] | None       | Publisher name         |
| date        | Optional[str] | None       | Publication date       |
| identifier  | str           | UUID       | Unique book identifier |

```python
@dataclass
class BookMetadata:
    title: str = "Untitled"
    author: Optional[str] = None
    language: str = "en"
    description: Optional[str] = None
    publisher: Optional[str] = None
    date: Optional[str] = None
    identifier: str = field(default_factory=lambda: str(uuid.uuid4()))
```

---

### Converter

**Lines:** 87-771

Main converter class for transforming HTML/MHTML to EPUB-ready content.

#### Constants

| Constant    | Value                                                                                                              | Description                         |
| ----------- | ------------------------------------------------------------------------------------------------------------------ | ----------------------------------- |
| REMOVE_TAGS | `["script", "style", "nav", "footer", "header", "aside", "iframe", "noscript"]`                                    | HTML tags to remove during cleaning |
| BLOCK_TAGS  | `["p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "pre"]`                                            | Tags preserved as block elements    |
| IMAGE_TYPES | `{"image/jpeg": ".jpg", "image/png": ".png", "image/gif": ".gif", "image/svg+xml": ".svg", "image/webp": ".webp"}` | Supported image MIME types          |

---

#### __init__

**Lines:** 119-123

Initialize the converter.

```python
def __init__(self):
    self._images: Dict[str, ExtractedImage] = {}
    self._base_url: Optional[str] = None
    self._image_url_map: Dict[str, str] = {}
```

---

#### convert

**Lines:** 125-179

Main entry point that detects file type and processes accordingly.

| Parameter  | Type          | Required | Default | Description                           |
| ---------- | ------------- | -------- | ------- | ------------------------------------- |
| input_path | Path          | Yes      | -       | Path to HTML/MHTML file               |
| base_url   | Optional[str] | No       | None    | Base URL for resolving relative links |

| Return Type                                                            | Description                    |
| ---------------------------------------------------------------------- | ------------------------------ |
| Tuple[BookMetadata, List[ExtractedChapter], Dict[str, ExtractedImage]] | Metadata, chapters, and images |

```python
def convert(
    self,
    input_path: Path,
    base_url: Optional[str] = None,
) -> Tuple[BookMetadata, List[ExtractedChapter], Dict[str, ExtractedImage]]:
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
```

---

#### _remap_image_urls

**Lines:** 181-225

Replace remote image URLs with local embedded images.

| Parameter | Type          | Required | Default | Description           |
| --------- | ------------- | -------- | ------- | --------------------- |
| soup      | BeautifulSoup | Yes      | -       | Parsed HTML to update |

---

#### _is_mhtml

**Lines:** 227-241

Check if content is MHTML format.

| Parameter | Type | Required | Default | Description      |
| --------- | ---- | -------- | ------- | ---------------- |
| content   | str  | Yes      | -       | Content to check |

| Return Type | Description          |
| ----------- | -------------------- |
| bool        | True if MHTML format |

```python
def _is_mhtml(self, content: str) -> bool:
    return "MIME-Version:" in content or "Content-Type: multipart/related" in content
```

---

#### _parse_html

**Lines:** 243-257

Parse HTML content with BeautifulSoup.

| Parameter | Type | Required | Default | Description           |
| --------- | ---- | -------- | ------- | --------------------- |
| content   | str  | Yes      | -       | HTML content to parse |

| Return Type   | Description          |
| ------------- | -------------------- |
| BeautifulSoup | Parsed HTML document |

```python
def _parse_html(self, content: str) -> BeautifulSoup:
    return BeautifulSoup(content, "lxml")
```

---

#### _parse_mhtml

**Lines:** 259-356

Parse MHTML content and extract HTML part. Handles quoted-printable encoding and other content transfer encodings.

| Parameter | Type | Required | Default | Description            |
| --------- | ---- | -------- | ------- | ---------------------- |
| content   | str  | Yes      | -       | MHTML content to parse |

| Return Type   | Description            |
| ------------- | ---------------------- |
| BeautifulSoup | Parsed HTML from MHTML |

**Algorithm:**
1. Try email parser first for proper multipart handling
2. Fall back to simple regex-based parser
3. Handle quoted-printable and base64 encoding
4. Return parsed HTML

---

#### _extract_mhtml_base

**Lines:** 358-385

Extract base URL from MHTML headers.

| Parameter | Type | Required | Default | Description   |
| --------- | ---- | -------- | ------- | ------------- |
| content   | str  | Yes      | -       | MHTML content |

| Return Type   | Description       |
| ------------- | ----------------- |
| Optional[str] | Base URL if found |

---

#### _extract_metadata

**Lines:** 387-428

Extract metadata from HTML document.

| Parameter     | Type          | Required | Default | Description                |
| ------------- | ------------- | -------- | ------- | -------------------------- |
| soup          | BeautifulSoup | Yes      | -       | Parsed HTML                |
| default_title | str           | Yes      | -       | Default title if not found |

| Return Type  | Description        |
| ------------ | ------------------ |
| BookMetadata | Extracted metadata |

**Metadata sources:**
- `<title>` tag
- `<meta name="author">`
- `<meta name="description">`
- `<meta property="og:description">`
- `<meta name="publisher">`
- `<meta property="og:site_name">`
- `<meta name="date">`

---

#### _extract_chapters

**Lines:** 430-527

Extract chapters from HTML document. Attempts to find chapter-like structures (article, section, h1-h6).

| Parameter | Type          | Required | Default | Description |
| --------- | ------------- | -------- | ------- | ----------- |
| soup      | BeautifulSoup | Yes      | -       | Parsed HTML |

| Return Type            | Description                |
| ---------------------- | -------------------------- |
| List[ExtractedChapter] | List of extracted chapters |

**Algorithm:**
1. Remove unwanted elements (script, style, nav, etc.)
2. Find main content area (article, main, div.content, body)
3. Find all headings (h1, h2, h3)
4. For each heading, extract:
   - Sibling content (elements after heading)
   - Child content (nested elements within heading's parent)
5. Create ExtractedChapter with unique ID

---

## Edge Cases

| Case                     | Handling                                         |
| ------------------------ | ------------------------------------------------ |
| No headings found        | Creates single chapter with entire body content  |
| Empty chapter content    | Falls back to child element content              |
| MHTML parsing failure    | Falls back to simple HTML parsing                |
| Image extraction failure | Logs warning, continues with available images    |
| Encoding issues          | Tries UTF-8 first, then latin-1 with replacement |
