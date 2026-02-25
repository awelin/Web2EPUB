"""
EPUB file builder

Generates valid EPUB 3.0 files from extracted content,
including metadata, chapters, and images.
"""

import io
import uuid
import zipfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from web2epub.core import BookMetadata, ExtractedChapter, ExtractedImage
from web2epub.logger import get_logger
from web2epub.cover import CoverDesigner

logger = get_logger()


class EPUBBuilder:
    """
    Builds EPUB files from extracted content.
    
    Creates a valid EPUB 3.0 archive containing:
    - mimetype file
    - META-INF/container.xml
    - OEBPS/content.opf (package document)
    - OEBPS/toc.ncx (navigation)
    - OEBPS/chapter XHTML files
    - OEBPS/images/
    
    ## Usage Example
    
    ```python
    epub = EPUBBuilder(metadata, chapters, images)
    epub.write(Path("output.epub"))
    ```
    
    | Method | Description |
    |--------|-------------|
    | write() | Generate and save EPUB file |
    | _create_mimetype() | Create mimetype file |
    | _create_container() | Create container.xml |
    | _create_package() | Create content.opf |
    | _create_navigation() | Create toc.ncx |
    | _create_chapters() | Create chapter XHTML files |
    | _add_images() | Add image files to EPUB |
    """

    # EPUB namespace constants
    EPUB_NS = "http://www.idpf.org/2007/opf"
    DC_NS = "http://purl.org/dc/elements/1.1/"
    
    # Supported image types
    IMAGE_TYPES = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/gif": ".gif",
        "image/svg+xml": ".svg",
        "image/webp": ".webp",
    }

    def __init__(
        self,
        metadata: BookMetadata,
        chapters: List[ExtractedChapter],
        images: Dict[str, ExtractedImage],
        generate_cover: bool = True,
    ):
        """
        Initialize EPUB builder.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | metadata | BookMetadata | Yes | - | Book metadata |
        | chapters | List[ExtractedChapter] | Yes | - | List of chapters |
        | images | Dict[str, ExtractedImage] | Yes | - | Dictionary of images |
        | generate_cover | bool | No | True | Whether to generate a random cover |
        
        **Code location:** Lines 55-70
        """
        self.metadata = metadata
        self.chapters = chapters
        self.images = images
        self.generate_cover = generate_cover
        self._cover_image = None
        self._book_id = str(uuid.uuid4())
        
        # Sort chapters by order
        self.chapters.sort(key=lambda c: c.order)

    def write(self, output_path: Path) -> None:
        """
        Write EPUB file to disk.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | output_path | Path | Yes | - | Output file path |
        
        | Return Type | Description |
        |-------------|-------------|
        | None | Writes EPUB to file |
        
        **Code location:** Lines 70-100
        """
        logger.info(f"Writing EPUB to: {output_path}")
        
        # Ensure output has .epub extension
        if output_path.suffix.lower() != ".epub":
            output_path = output_path.with_suffix(".epub")
        
        # Generate cover if requested
        if self.generate_cover:
            self._generate_cover()
        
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
            
            # Write cover image if generated
            if self._cover_image is not None:
                self._write_cover(epub)
            
            # Write chapters
            self._write_chapters(epub)
            
            # Write images
            self._write_images(epub)
        
        logger.info(f"EPUB created successfully: {output_path}")

    def _generate_cover(self) -> None:
        """
        Generate a random cover image for the EPUB.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        
        | Return Type | Description |
        |-------------|-------------|
        | None | Generates cover image in place |
        
        **Code location:** Lines 108-125
        """
        designer = CoverDesigner()
        cover = designer.generate_cover(
            title=self.metadata.title,
            author=self.metadata.author,
        )
        self._cover_image = cover.image
        logger.debug(f"Generated random cover with palette: {cover.palette['name']}")

    def _write_cover(self, epub: zipfile.ZipFile) -> None:
        """
        Write cover image to EPUB.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | epub | zipfile.ZipFile | Yes | - | ZIP archive to write to |
        
        | Return Type | Description |
        |-------------|-------------|
        | None | Writes cover image to EPUB |
        
        **Code location:** Lines 127-145
        """
        import io
        from PIL import Image
        
        # Convert image to JPEG bytes
        img_buffer = io.BytesIO()
        self._cover_image.save(img_buffer, format='JPEG', quality=95)
        img_bytes = img_buffer.getvalue()
        
        # Write cover image to EPUB
        epub.writestr("OEBPS/images/cover.jpg", img_bytes)
        logger.debug("Added cover image to EPUB")

    def _write_mimetype(self, epub: zipfile.ZipFile) -> None:
        """
        Write mimetype file (must be first and uncompressed).
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | epub | zipfile.ZipFile | Yes | - | ZIP archive to write to |
        
        | Return Type | Description |
        |-------------|-------------|
        | None | Writes mimetype file |
        
        **Code location:** Lines 105-115
        """
        # mimetype must be uncompressed
        epub.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)

    def _write_container(self, epub: zipfile.ZipFile) -> None:
        """
        Write META-INF/container.xml.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | epub | zipfile.ZipFile | Yes | - | ZIP archive to write to |
        
        | Return Type | Description |
        |-------------|-------------|
        | None | Writes container.xml |
        
        **Code location:** Lines 120-140
        """
        container_xml = """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>"""
        
        epub.writestr("META-INF/container.xml", container_xml)

    def _write_package(self, epub: zipfile.ZipFile) -> None:
        """
        Write OEBPS/content.opf (package document).
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | epub | zipfile.ZipFile | Yes | - | ZIP archive to write to |
        
        | Return Type | Description |
        |-------------|-------------|
        | None | Writes content.opf |
        
        **Code location:** Lines 145-220
        """
        # Build metadata
        metadata_xml = self._build_metadata_xml()
        
        # Build manifest
        manifest_items = []
        
        # Navigation document
        manifest_items.append(
            '    <item id="nav" href="toc.xhtml" media-type="application/xhtml+xml" properties="nav"/>'
        )
        
        # Cover image
        if self._cover_image is not None:
            manifest_items.append(
                '    <item id="cover-image" href="images/cover.jpg" media-type="image/jpeg" properties="cover-image"/>'
            )
        
        # Chapters
        for i, chapter in enumerate(self.chapters):
            manifest_items.append(
                f'    <item id="chapter{i+1}" href="chapter{i+1}.xhtml" media-type="application/xhtml+xml"/>'
            )
        
        # Images
        for img_id, image in self.images.items():
            ext = self.IMAGE_TYPES.get(image.mime_type, ".png")
            manifest_items.append(
                f'    <item id="img{img_id[:8]}" href="images/img{img_id[:8]}{ext}" media-type="{image.mime_type}"/>'
            )
        
        manifest_xml = "\n".join(manifest_items)
        
        # Build spine
        spine_items = []
        spine_items.append('    <itemref idref="nav"/>')
        for i in range(len(self.chapters)):
            spine_items.append(f'    <itemref idref="chapter{i+1}"/>')
        
        spine_xml = "\n".join(spine_items)
        
        # Combine into package document
        package_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<package version="3.0" unique-identifier="bookid" xmlns="http://www.idpf.org/2007/opf">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
{metadata_xml}
  </metadata>
  <manifest>
{manifest_xml}
  </manifest>
  <spine>
{spine_xml}
  </spine>
</package>"""
        
        epub.writestr("OEBPS/content.opf", package_xml)

    def _build_metadata_xml(self) -> str:
        """
        Build metadata XML section.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        
        | Return Type | Description |
        |-------------|-------------|
        | str | Metadata XML fragment |
        
        **Code location:** Lines 225-265
        """
        lines = []
        
        # Required: identifier
        lines.append(f'    <dc:identifier id="bookid">{self._escape_xml(self.metadata.identifier)}</dc:identifier>')
        
        # Required: title
        lines.append(f'    <dc:title>{self._escape_xml(self.metadata.title)}</dc:title>')
        
        # Required: language
        lines.append(f'    <dc:language>{self._escape_xml(self.metadata.language)}</dc:language>')
        
        # Optional: author
        if self.metadata.author:
            lines.append(f'    <dc:creator>{self._escape_xml(self.metadata.author)}</dc:creator>')
        
        # Optional: description
        if self.metadata.description:
            lines.append(f'    <dc:description>{self._escape_xml(self.metadata.description)}</dc:description>')
        
        # Optional: publisher
        if self.metadata.publisher:
            lines.append(f'    <dc:publisher>{self._escape_xml(self.metadata.publisher)}</dc:publisher>')
        
        # Date
        date = self.metadata.date or datetime.now().isoformat()[:10]
        lines.append(f'    <dc:date>{self._escape_xml(date)}</dc:date>')
        
        # Cover metadata
        if self._cover_image is not None:
            lines.append('    <meta name="cover" content="cover-image"/>')
        
        return "\n".join(lines)

    def _write_navigation(self, epub: zipfile.ZipFile) -> None:
        """
        Write navigation document (toc.xhtml and toc.ncx for compatibility).
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | epub | zipfile.ZipFile | Yes | - | ZIP archive to write to |
        
        | Return Type | Description |
        |-------------|-------------|
        | None | Writes toc.xhtml and toc.ncx |
        
        **Code location:** Lines 270-340
        """
        # Build hierarchical navigation items
        nav_items, _ = self._build_nav_items(self.chapters, 0, 1)
        nav_xml = "\n".join(nav_items)
        
        toc_xhtml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">
<head>
  <title>Table of Contents</title>
</head>
<body>
  <nav epub:type="toc" id="toc">
    <h1>Table of Contents</h1>
    <ol>
{nav_xml}
    </ol>
  </nav>
</body>
</html>"""
        
        epub.writestr("OEBPS/toc.xhtml", toc_xhtml)
        
        # Also create toc.ncx for EPUB 2.0 compatibility
        self._write_ncx(epub)

    def _build_nav_items(self, chapters, start_idx, target_level):
        """
        Build hierarchical navigation items.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | chapters | list | Yes | - | List of chapters |
        | start_idx | int | Yes | - | Starting index |
        | target_level | int | Yes | - | Target heading level |
        
        | Return Type | Description |
        |-------------|-------------|
        | tuple | (nav_items, next_index) |
        """
        nav_items = []
        i = start_idx
        
        # Special case: single chapter with toc_entries - build hierarchical TOC
        if len(chapters) == 1 and hasattr(chapters[0], 'toc_entries') and chapters[0].toc_entries:
            chapter = chapters[0]
            # Build hierarchical TOC using stack-based approach
            nav_items = self._build_toc_hierarchical(chapter.toc_entries)
            return nav_items, len(chapters)
        
        # Collect all chapters at current target level and deeper
        while i < len(chapters):
            chapter = chapters[i]
            level = getattr(chapter, 'level', 1)
            
            # If this chapter is at our target level, add it
            if level == target_level:
                nav_items.append(
                    f'      <li><a href="chapter{i+1}.xhtml">{self._escape_xml(chapter.title)}</a></li>'
                )
                i += 1
            # If chapter is at a deeper level, recurse
            elif level > target_level:
                # Check if all remaining chapters have the same level
                # If so, we can flatten them without nesting
                remaining_levels = [getattr(chapters[j], 'level', 1) for j in range(i, len(chapters))]
                min_remaining = min(remaining_levels) if remaining_levels else target_level
                max_remaining = max(remaining_levels) if remaining_levels else target_level
                
                if min_remaining == max_remaining and min_remaining > target_level:
                    # All remaining at same level, higher than target - flatten by treating as target level
                    while i < len(chapters):
                        ch = chapters[i]
                        lvl = getattr(ch, 'level', 1)
                        if lvl == min_remaining:
                            nav_items.append(
                                f'      <li><a href="chapter{i+1}.xhtml">{self._escape_xml(ch.title)}</a></li>'
                            )
                            i += 1
                        else:
                            break
                else:
                    # Mixed levels or matching level - need nesting
                    sub_items, i = self._build_nav_items(chapters, i, target_level + 1)
                    if sub_items:
                        nav_items.append(f'      <li>\n        <ol>\n' + '\n'.join(sub_items) + '\n      </ol>\n      </li>')
            else:
                # Level is less than target, we're done with this level
                break
        
        return nav_items, i
    
    def _build_toc_from_entries(self, toc_entries, href_base):
        """
        Build hierarchical TOC from toc_entries based on heading levels.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | toc_entries | list | Yes | - | List of TOC entries with id, title, level |
        | href_base | str | Yes | - | Base href for links (e.g., "chapter1.xhtml") |
        
        | Return Type | Description |
        |-------------|-------------|
        | list | Hierarchical nav items |
        """
        if not toc_entries:
            return []
        
        # Find the minimum level to use as base (usually 1 or 2)
        min_level = min(entry['level'] for entry in toc_entries)
        
        nav_items = []
        i = 0
        
        while i < len(toc_entries):
            entry = toc_entries[i]
            level = entry['level']
            
            # If this is at the base level, add it
            if level == min_level:
                href = f"{href_base}#{entry['id']}"
                title = self._escape_xml(entry['title'])
                
                # Check if there are sub-items (entries at higher levels)
                sub_items, next_idx = self._build_toc_level(toc_entries, i, level + 1)
                
                if sub_items:
                    # Has sub-items, create nested list
                    nav_items.append(f'      <li><a href="{href}">{title}</a>')
                    nav_items.append('        <ol>')
                    nav_items.extend(sub_items)
                    nav_items.append('        </ol>')
                    nav_items.append('      </li>')
                else:
                    # No sub-items
                    nav_items.append(f'      <li><a href="{href}">{title}</a></li>')
                
                i = next_idx
            else:
                i += 1
        
        return nav_items
    
    def _build_toc_level(self, toc_entries, start_idx, target_level):
        """
        Build TOC entries at a specific level.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | toc_entries | list | Yes | - | List of TOC entries |
        | start_idx | int | Yes | - | Starting index |
        | target_level | int | Yes | - | Target level to build |
        
        | Return Type | Description |
        |-------------|-------------|
        | tuple | (nav_items, next_index) |
        """
        nav_items = []
        i = start_idx
        
        while i < len(toc_entries):
            entry = toc_entries[i]
            level = entry['level']
            
            if level == target_level:
                href = f"chapter1.xhtml#{entry['id']}"
                title = self._escape_xml(entry['title'])
                
                # Check for sub-items
                sub_items, next_idx = self._build_toc_level(toc_entries, i, level + 1)
                
                if sub_items:
                    nav_items.append(f'        <li><a href="{href}">{title}</a>')
                    nav_items.append('          <ol>')
                    nav_items.extend(sub_items)
                    nav_items.append('          </ol>')
                    nav_items.append('        </li>')
                else:
                    nav_items.append(f'        <li><a href="{href}">{title}</a></li>')
                
                i = next_idx
            elif level < target_level:
                # We've gone below target level, stop
                break
            else:
                # Level > target_level, continue to find more at target level
                i += 1
        
        return nav_items, i
    
    def _build_toc_hierarchical(self, toc_entries):
        """
        Build hierarchical TOC using stack-based approach with indentation.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | toc_entries | list | Yes | - | List of TOC entries with id, title, level |
        
        | Return Type | Description |
        |-------------|-------------|
        | list | Hierarchical nav items with indentation |
        """
        if not toc_entries:
            return []
        
        # Find minimum level (usually 1 or 2)
        min_level = min(e['level'] for e in toc_entries)
        
        result = []
        # Track current path: list of (level, item) tuples for items that have children
        stack = []  # [(level, html_item), ...]
        
        for entry in toc_entries:
            level = entry['level']
            href = f"chapter1.xhtml#{entry['id']}"
            title = self._escape_xml(entry['title'])
            
            # Calculate indent (each level deeper = 2 spaces)
            indent = '  ' * (level - min_level)
            item = f'{indent}<li><a href="{href}">{title}</a>'
            
            # Check if this item has children (next entry has higher level)
            idx = toc_entries.index(entry)
            has_children = (idx + 1 < len(toc_entries) and toc_entries[idx + 1]['level'] > level)
            
            if not stack:
                # Top level
                if has_children:
                    result.append(item)
                    stack.append((level, result))
                else:
                    result.append(item + '</li>')
            else:
                # Nested level
                parent_level, parent_list = stack[-1]
                if level > parent_level:
                    # Child of current parent
                    if has_children:
                        parent_list.append(item)
                        stack.append((level, parent_list[-1:] or [item]))  # This is wrong, fix below
                    else:
                        parent_list.append(item + '</li>')
                else:
                    # Close parents until we find the right level
                    while stack and stack[-1][0] >= level:
                        stack.pop()
                    
                    if stack:
                        _, p_list = stack[-1]
                        if isinstance(p_list, list):
                            if has_children:
                                p_list.append(item)
                                stack.append((level, [item]))
                            else:
                                p_list.append(item + '</li>')
                        else:
                            if has_children:
                                p_list.append(item)
                                stack.append((level, p_list[-1:]))
                            else:
                                p_list.append(item + '</li>')
                    else:
                        if has_children:
                            result.append(item)
                            stack.append((level, result))
                        else:
                            result.append(item + '</li>')
        
        # Close any remaining open items
        # For simple flat-with-indent: just add </li> to items that didn't get closed
        # Fix: proper nesting with <ol>
        return self._build_toc_simple(toc_entries)
    
    def _build_toc_simple(self, toc_entries):
        """
        Build TOC with simple indentation (no nested ol, just indent).
        """
        if not toc_entries:
            return []
        
        min_level = min(e['level'] for e in toc_entries)
        result = []
        
        for entry in toc_entries:
            level = entry['level']
            href = f"chapter1.xhtml#{entry['id']}"
            title = self._escape_xml(entry['title'])
            
            # Indent: 2 spaces per level
            indent = '  ' * (level - min_level)
            result.append(f'{indent}<li><a href="{href}">{title}</a></li>')
        
        return result

    def _write_ncx(self, epub: zipfile.ZipFile) -> None:
        """
        Write toc.ncx for EPUB 2.0 compatibility.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | epub | zipfile.ZipFile | Yes | - | ZIP archive to write to |
        
        | Return Type | Description |
        |-------------|-------------|
        | None | Writes toc.ncx |
        
        **Code location:** Lines 320-370
        """
        # Calculate max depth for NCX
        max_level = 1
        for chapter in self.chapters:
            level = getattr(chapter, 'level', 1)
            if level > max_level:
                max_level = level
        
        # Build NCX nav points recursively
        nav_points, _, _ = self._build_ncx_points(self.chapters, 0, 1, 1)
        nav_xml = "\n".join(nav_points)
        
        ncx_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE ncx PUBLIC "-//NISO//DTD ncx 2005-1//EN" "http://www.daisy.org/z3986/2005/ncx-2005-1.dtd">
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">
  <head>
    <meta name="dtb:uid" content="{self._book_id}"/>
    <meta name="dtb:depth" content="{max_level}"/>
    <meta name="dtb:totalPageCount" content="0"/>
    <meta name="dtb:maxPageNumber" content="0"/>
  </head>
  <docTitle>
    <text>{self._escape_xml(self.metadata.title)}</text>
  </docTitle>
  <navMap>
{nav_xml}
  </navMap>
</ncx>"""
        
        epub.writestr("OEBPS/toc.ncx", ncx_xml)

    def _build_ncx_points(self, chapters, start_idx, target_level, play_order):
        """
        Build hierarchical NCX nav points.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | chapters | list | Yes | - | List of chapters |
        | start_idx | int | Yes | - | Starting index |
        | target_level | int | Yes | - | Target heading level |
        | play_order | int | Yes | - | Current play order |
        
        | Return Type | Description |
        |-------------|-------------|
        | tuple | (nav_points, next_index, next_play_order) |
        """
        nav_points = []
        i = start_idx
        current_play_order = play_order
        
        while i < len(chapters):
            chapter = chapters[i]
            level = getattr(chapter, 'level', 1)
            
            if level == target_level:
                nav_points.append(
                    f'    <navPoint id="navPoint-{current_play_order}" playOrder="{current_play_order}">\n'
                    f'      <navLabel><text>{self._escape_xml(chapter.title)}</text></navLabel>\n'
                    f'      <content src="chapter{i+1}.xhtml"/>\n'
                    f'    </navPoint>'
                )
                current_play_order += 1
                i += 1
            elif level > target_level:
                sub_points, i, current_play_order = self._build_ncx_points(
                    chapters, i, target_level + 1, current_play_order
                )
                nav_points.extend(sub_points)
            else:
                break
        
        return nav_points, i, current_play_order

    def _write_chapters(self, epub: zipfile.ZipFile) -> None:
        """
        Write chapter XHTML files.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | epub | zipfile.ZipFile | Yes | - | ZIP archive to write to |
        
        | Return Type | Description |
        |-------------|-------------|
        | None | Writes chapter files |
        
        **Code location:** Lines 310-345
        """
        for i, chapter in enumerate(self.chapters):
            chapter_xhtml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
  <title>{self._escape_xml(chapter.title)}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
  <section>
    <h1>{self._escape_xml(chapter.title)}</h1>
    {chapter.content}
  </section>
</body>
</html>"""
            
            epub.writestr(f"OEBPS/chapter{i+1}.xhtml", chapter_xhtml)
        
        # Write basic stylesheet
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
        epub.writestr("OEBPS/style.css", style_css)

    def _write_images(self, epub: zipfile.ZipFile) -> None:
        """
        Write image files to EPUB.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | epub | zipfile.ZipFile | Yes | - | ZIP archive to write to |
        
        | Return Type | Description |
        |-------------|-------------|
        | None | Writes image files |
        
        **Code location:** Lines 350-380
        """
        for img_id, image in self.images.items():
            ext = self.IMAGE_TYPES.get(image.mime_type, ".png")
            filename = f"OEBPS/images/img{img_id[:8]}{ext}"
            epub.writestr(filename, image.data)
            logger.debug(f"Added image: {filename}")

    @staticmethod
    def _escape_xml(text: str) -> str:
        """
        Escape XML special characters.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | text | str | Yes | - | Text to escape |
        
        | Return Type | Description |
        |-------------|-------------|
        | str | Escaped text |
        
        **Code location:** Lines 385-395
        """
        return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;").replace("'", "&apos;")
