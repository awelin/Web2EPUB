# epub.py - EPUB Builder

> **Tip:** This documentation was generated following the `codebase-documentation-generator` skill.

## File Overview

Generates valid EPUB 3.0 files from extracted content, including metadata, chapters, images, and randomly generated covers.

## Location
- Path: `src/web2epub/epub.py`
- Lines: 1-500
- Purpose: Creates EPUB archive structure with optional cover generation

## Imports

| Import | Why Used |
|--------|----------|
| `io` | In-memory file operations |
| `uuid` | Generate unique book ID |
| `zipfile` | Create EPUB (ZIP) archive |
| `datetime` | Default publication date |
| `Path` | File path operations |
| `CoverDesigner` | Generate random cover designs |

---

## Classes

### EPUBBuilder

**Lines:** 22-500

Builds EPUB files from extracted content with optional random cover generation.

#### Constants

| Constant | Value | Description |
|----------|-------|-------------|
| EPUB_NS | `"http://www.idpf.org/2007/opf"` | EPUB namespace |
| DC_NS | `"http://purl.org/dc/elements/1.1/"` | Dublin Core namespace |
| IMAGE_TYPES | `{"image/jpeg": ".jpg", "image/png": ".png", "image/gif": ".gif", "image/svg+xml": ".svg", "image/webp": ".webp"}` | MIME type to extension mapping |

#### Method Overview

| Method | Description |
|--------|-------------|
| `write()` | Generate and save EPUB file |
| `_generate_cover()` | Generate a random cover image |
| `_write_cover()` | Write cover image to EPUB |
| `_write_mimetype()` | Create mimetype file |
| `_write_container()` | Create container.xml |
| `_write_package()` | Create content.opf |
| `_write_navigation()` | Create toc.xhtml |
| `_write_ncx()` | Create toc.ncx for EPUB 2.0 |
| `_write_chapters()` | Create chapter XHTML files |
| `_write_images()` | Add image files to EPUB |

---

#### __init__

**Lines:** 65-93

Initialize EPUB builder.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| metadata | BookMetadata | Yes | - | Book metadata |
| chapters | List[ExtractedChapter] | Yes | - | List of chapters |
| images | Dict[str, ExtractedImage] | Yes | - | Dictionary of images |
| generate_cover | bool | No | True | Whether to generate a random cover |

```python
def __init__(
    self,
    metadata: BookMetadata,
    chapters: List[ExtractedChapter],
    images: Dict[str, ExtractedImage],
    generate_cover: bool = True,
):
    self.metadata = metadata
    self.chapters = chapters
    self.images = images
    self.generate_cover = generate_cover
    self._cover_image = None
    self._book_id = str(uuid.uuid4())
```
    # Sort chapters by order
    self.chapters.sort(key=lambda c: c.order)
```

---

#### write

**Lines:** 90-130

Write EPUB file to disk.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| output_path | Path | Yes | - | Output file path |

| Return Type | Description |
|-------------|-------------|
| None | Writes EPUB to file |

```python
def write(self, output_path: Path) -> None:
    logger.info(f"Writing EPUB to: {output_path}")
    
    # Ensure output has .epub extension
    if output_path.suffix.lower() != ".epub":
        output_path = output_path.with_suffix(".epub")
    
    # Create the EPUB (ZIP) archive
    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as epub:
        # Write mimetype first (must be uncompressed)
        self._write_mimetype(epub)
        
        # Write META-INF/container.xml
        self._write_container(epub)
        
        # Write OEBPS/content.opf
        self._write_package(epub)
        
        # Write navigation
        self._write_navigation(epub)
        
        # Write chapters
        self._write_chapters(epub)
        
        # Write images
        self._write_images(epub)
    
    logger.info(f"EPUB created successfully: {output_path}")
```

---

#### _write_mimetype

**Lines:** 132-147

Write mimetype file (must be first and uncompressed).

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| epub | zipfile.ZipFile | Yes | - | ZIP archive to write to |

```python
def _write_mimetype(self, epub: zipfile.ZipFile) -> None:
    # mimetype must be uncompressed
    epub.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
```

---

#### _write_container

**Lines:** 149-170

Write META-INF/container.xml.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| epub | zipfile.ZipFile | Yes | - | ZIP archive to write to |

```python
def _write_container(self, epub: zipfile.ZipFile) -> None:
    container_xml = """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>"""
    
    epub.writestr("META-INF/container.xml", container_xml)
```

---

#### _write_package

**Lines:** 172-234

Write OEBPS/content.opf (package document).

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| epub | zipfile.ZipFile | Yes | - | ZIP archive to write to |

**Package structure:**
- Metadata (Dublin Core)
- Manifest (all resources)
- Spine (reading order)

---

#### _build_metadata_xml

**Lines:** 236-276

Build metadata XML section.

| Return Type | Description |
|-------------|-------------|
| str | Metadata XML fragment |

**Metadata fields:**
- dc:identifier (required)
- dc:title (required)
- dc:language (required)
- dc:creator (optional - author)
- dc:description (optional)
- dc:publisher (optional)
- dc:date (optional)

---

#### _write_navigation

**Lines:** 278-320

Write navigation document (toc.xhtml and toc.ncx for compatibility).

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| epub | zipfile.ZipFile | Yes | - | ZIP archive to write to |

Creates:
- toc.xhtml (EPUB 3.0 navigation)
- toc.ncx (EPUB 2.0 compatibility)

---

#### _write_ncx

**Lines:** 322-365

Write toc.ncx for EPUB 2.0 compatibility.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| epub | zipfile.ZipFile | Yes | - | ZIP archive to write to |

---

#### _write_chapters

**Lines:** 367-423

Write chapter XHTML files.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| epub | zipfile.ZipFile | Yes | - | ZIP archive to write to |

**Also writes:**
- style.css (basic styling)

```python
style_css = """body {
  font-family: Georgia, serif;
  line-height: 1.6;
  margin: 1em;
  padding: 0;
}

h1, h2, h3, h4, h5, h6 {
  font-family: Helvetica, Arial, sans-serif;
  margin-top: 1.5em;
  margin-bottom: 0.5em;
}

p {
  text-indent: 1.5em;
  margin-bottom: 0.5em;
}

img {
  max-width: 100%;
  height: auto;
}
"""
```

---

#### _write_images

**Lines:** 425-443

Write image files to EPUB.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| epub | zipfile.ZipFile | Yes | - | ZIP archive to write to |

---

#### _escape_xml

**Lines:** 445-460

Escape XML special characters.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| text | str | Yes | - | Text to escape |

| Return Type | Description |
|-------------|-------------|
| str | Escaped text |

```python
@staticmethod
def _escape_xml(text: str) -> str:
    return text.replace("&", "&")
        .replace("<", "<")
        .replace(">", ">")
        .replace('"', """)
        .replace("'", "'")
```

---

## EPUB Structure Generated

```
output.epub
├── mimetype                          (application/epub+zip, uncompressed)
├── META-INF/
│   └── container.xml                 (Points to OEBPS/content.opf)
└── OEBPS/
    ├── content.opf                   (Package document - metadata, manifest, spine)
    ├── toc.xhtml                     (EPUB 3.0 navigation)
    ├── toc.ncx                       (EPUB 2.0 navigation)
    ├── style.css                     (Basic styling)
    ├── chapter1.xhtml                (Chapter 1)
    ├── chapter2.xhtml                (Chapter 2)
    └── images/
        ├── img[uuid8].jpg           (Embedded images)
        └── ...
```

---

## Usage

```python
from pathlib import Path
from web2epub import Converter, EPUBBuilder

# Convert HTML/MHTML to structured data
converter = Converter()
metadata, chapters, images = converter.convert(Path("input.html"))

# Build EPUB file
epub = EPUBBuilder(metadata, chapters, images)
epub.write(Path("output.epub"))
```
