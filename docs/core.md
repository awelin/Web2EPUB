# core.py - HTML/MHTML Converter

> **Tip:** This documentation was generated following the `codebase-documentation-generator` skill.

## File Overview

Parses HTML and MHTML files, extracts content and images for EPUB generation. Uses **ALL-CONTENT extraction** (like Ctrl+A) to get everything visible on the page.

## Location

- Path: `src/web2epub/core.py`
- Lines: 1-700
- Purpose: Core conversion logic for HTML/MHTML to EPUB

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
| `copy`                | Clone soup without modifying original   |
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

---

### ExtractedChapter

**Lines:** 45-62

Represents a chapter extracted from HTML content.

| Field   | Type | Description                 |
| ------- | ---- | --------------------------- |
| id      | str  | Unique chapter identifier   |
| title   | str  | Chapter title               |
| content | str  | HTML content of the chapter |
| order   | int  | Chapter order in the book   |

---

### BookMetadata

**Lines:** 65-86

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

---

### Converter

**Lines:** 89-700

Main converter class for transforming HTML/MHTML to EPUB-ready content.

#### Constants

| Constant    | Value                                                                                                              | Description         |
| ----------- | ------------------------------------------------------------------------------------------------------------------ | ------------------- |
| REMOVE_TAGS | `["script", "style", "nav", "footer", "header", "aside", "iframe", "noscript"]`                                    | HTML tags to remove |
| BLOCK_TAGS  | `["p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "pre"]`                                            | Block elements      |
| IMAGE_TYPES | `{"image/jpeg": ".jpg", "image/png": ".png", "image/gif": ".gif", "image/svg+xml": ".svg", "image/webp": ".webp"}` | Image MIME types    |

---

## Conversion Process

### Step 1: Read File (Line 155)

```python
content = input_path.read_text(encoding="utf-8")
```

**HOW:** Opens the file and reads all content as UTF-8 string.

**WHY:** Need raw HTML/MHTML string for parsing.

---

### Step 2: Detect Format (Line 158)

```python
is_mhtml = self._is_mhtml(content)
```

**HOW:** Checks if content contains `"MIME-Version:"` or `"Content-Type: multipart/related"`.

**WHY:** MHTML files have embedded images that need special extraction.

---

### Step 3: Parse HTML (Lines 162-166)

```python
if is_mhtml:
    soup = self._parse_mhtml(content)  # Complex MHTML parsing
else:
    soup = self._parse_html(content)    # Simple HTML parsing
```

**HOW:** 
- `_parse_html`: Uses `BeautifulSoup(content, "lxml")` 
- `_parse_mhtml`: Uses Python `email` parser to extract HTML part, handles quoted-printable encoding

**WHY:** Different formats need different parsing strategies.

---

### Step 4: Extract Images (Line 169)

```python
images = self._extract_images(soup, content if is_mhtml else None)
```

**HOW:** 
- For HTML: Finds all `<img>` tags, downloads images, embeds as base64
- For MHTML: Extracts embedded images by Content-ID (CID)

**WHY:** Images must be embedded in EPUB, not linked externally.

---

### Step 5: Remap URLs (Line 173)

```python
self._remap_image_urls(soup)
```

**HOW:** Replaces `src="https://..."` with `src="images/img123.jpg"` pointing to embedded images.

**WHY:** External URLs won't work in offline EPUB.

---

### Step 6: Extract Metadata (Line 176)

```python
metadata = self._extract_metadata(soup, input_path.stem)
```

**HOW:** Searches for:
- `<title>` → metadata.title
- `<meta name="author">` → metadata.author  
- `<meta name="description">` → metadata.description

**WHY:** EPUB requires metadata for e-reader display.

---

### Step 7: Extract ALL Content (Line 177) - THE KEY METHOD

```python
chapters = self._extract_all_content(soup)
```

**HOW:** This is the main extraction method - see detailed breakdown below.

---

## _extract_all_content - Detailed Breakdown

**Lines:** 433-512

This method extracts EVERYTHING visible on the page, like selecting all text with Ctrl+A.

---

### Step 1: Clone Soup (Lines 456-458)

```python
from copy import copy
soup_clone = copy(soup)
```

**HOW:** Uses Python's `copy.deepcopy()` on BeautifulSoup object.

**WHY:** We're about to modify (decompose) elements. Must not affect the original soup used for image extraction.

---

### Step 2: Remove Non-Content Tags (Lines 461-468)

```python
remove_tags = [
    'script',    # JavaScript code - never visible
    'style',     # CSS styling - never visible
    'nav',       # Navigation menus
    'header',    # Site headers
    'footer',    # Site footers  
    'aside',     # Sidebar content
    'iframe',    # Embedded frames
    'noscript',  # Fallback for no-JS
    'form',      # Form elements
    'input',     # Input fields
    'button',    # Buttons
    'textarea',  # Text areas
    'select',    # Dropdowns
    'option',    # Dropdown options
    'canvas',    # Canvas graphics
    'svg',       # Vector graphics
    'path',      # SVG paths
    'meta',      # Metadata
    'link',      # CSS/icon links
    'br',        # Line breaks (VISIBLE - kept in output)
    'hr'         # Horizontal rules (VISIBLE - kept in output)
]
for tag in remove_tags:
    for element in soup_clone.find_all(tag):
        element.decompose()
```

**HOW:** 
- `find_all(tag)` returns a list of ALL elements with that tag name
- `decompose()` removes element from DOM tree entirely

**WHY:** These 18 tag types NEVER produce visible text content in a browser. They are:
- Code/styling (script, style)
- Navigation (nav, header, footer)
- Forms (form, input, button)
- Graphics (canvas, svg)
- Metadata (meta, link)

**NOTE:** `<br>` and `<hr>` are KEPT because they ARE visible formatting elements:
- `<br>` = line break (visible spacing)
- `<hr>` = horizontal rule (visible line)

---

### Step 3: Get Title (Lines 471-472)

```python
title_tag = soup_clone.find("title")
chapter_title = title_tag.get_text(strip=True) if title_tag else "All Content"
```

**HOW:**
- `find("title")` gets the first `<title>` element
- `get_text(strip=True)` extracts text, removing leading/trailing whitespace

**WHY:** 
- Every valid HTML page has a `<title>` in `<head>`
- This becomes the chapter/book title in EPUB

---

### Step 4: Find Body (Line 475)

```python
body = soup_clone.find("body")
```

**HOW:** BeautifulSoup's `find("body")` locates the `<body>` element.

**WHY:** 
- In HTML, ALL visible content is inside `<body>`
- Everything in `<head>` is metadata, not visible content

---

### Step 5: Remove Hidden Elements (Lines 479-487)

**5a. CSS Hidden Elements:**
```python
for elem in body.find_all(style=lambda x: x and (
    'display:none' in x or 
    'display: none' in x or
    'visibility:hidden' in x or 
    'visibility: hidden' in x
)):
    elem.decompose()
```

**HOW:** 
- `find_all(style=lambda...)` finds elements with specific style attribute
- Lambda checks if style contains hidden CSS properties

**WHY:** Elements with `display:none` or `visibility:hidden` are in DOM but not visible to user.

---

**5b. ARIA Hidden Elements:**
```python
for elem in body.find_all(attrs={'aria-hidden': 'true'}):
    elem.decompose()
```

**HOW:** `attrs={'aria-hidden': 'true'}` finds elements with this ARIA attribute.

**WHY:** Screen reader-only content has `aria-hidden="true"` - not visible to sighted users.

---

### Step 6: Find Main Content Area (Lines 490-497)

```python
main_content = (
    body.find("main") or                    # Priority 1: <main> HTML5
    body.find("article") or                 # Priority 2: <article> 
    body.find("div", class_=re.compile(      # Priority 3: div with class
        r"content|main|article|post|entry", 
        re.I                                # Case-insensitive
    ))
)

if main_content:
    content_to_use = main_content
else:
    content_to_use = body
```

**HOW:**
- Tries each selector in order until one succeeds
- `find()` returns first match or None
- `or` chains work because None is falsy
- Regex matches common content class names

**WHY:** Modern websites wrap main content in semantic tags:
- `<main>` - Primary content (HTML5)
- `<article>` - Self-contained content (blog posts)
- `<div class="content">` - Common pattern

Falls back to entire body if none found.

---

### Step 7: Convert to String (Line 500)

```python
final_content = str(content_to_use)
```

**HOW:** `str()` serializes BeautifulSoup element back to HTML string.

**WHY:** EPUB builder needs raw HTML string, not BeautifulSoup object.

---

### Step 8: Create Chapter (Lines 503-512)

```python
chapters.append(ExtractedChapter(
    id=str(uuid.uuid4()),      # Generate unique ID
    title=chapter_title,        # From <title> tag
    content=final_content,      # HTML string from body/main
    order=0,                   # First/only chapter
    level=1,                   # Top-level heading
))

return chapters
```

**HOW:** Creates ExtractedChapter dataclass with all extracted data.

**WHY:** EPUB builder expects structured chapter data.

---

## Summary Table

| Step | Line | Action              | HOW                            | WHY                   |
| ---- | ---- | ------------------- | ------------------------------ | --------------------- |
| 1    | 458  | Clone soup          | `copy(soup)`                   | Don't modify original |
| 2    | 468  | Remove 18 tag types | `find_all()` + `decompose()`   | Never visible (except br/hr)   |
| 3    | 472  | Get title           | `find("title")` + `get_text()` | Chapter name          |
| 4    | 475  | Find body           | `find("body")`                 | Contains all visible  |
| 5    | 487  | Remove hidden       | CSS + ARIA checks              | Invisible to user     |
| 6    | 497  | Find main           | Semantic tags priority         | Get relevant content  |
| 7    | 500  | Convert to string   | `str(element)`                 | Serialize for EPUB    |
| 8    | 512  | Create chapter      | ExtractedChapter()             | Wrap in structure     |

---

## Edge Cases

| Case               | Handling                                    |
| ------------------ | ------------------------------------------- |
| No `<main>` found  | Falls back to `<body>`                      |
| No `<body>` found  | Falls back to entire soup                   |
| No `<title>` found | Uses "All Content"                          |
| Hidden elements    | Automatically removed                       |
| ChatGPT pages      | Extracts full conversation                  |
| JavaScript content | Only static HTML extracted (JS doesn't run) |
