# cover.py - Random Cover Designer

> **Tip:** This documentation was generated following the `codebase-documentation-generator` skill.

## File Overview

Generates aesthetically pleasing random covers for EPUB files using design principles from various artistic movements.

## Location
- Path: `src/web2epub/cover.py`
- Lines: 1-350
- Purpose: Create random, visually appealing EPUB covers

## Design Philosophy

The cover designer applies artistic principles inspired by various design movements:

- **Chromatic Silence**: Bold primaries with restraint
- **Analog Meditation**: Warm, muted earth tones
- **Geometric Silence**: Swiss-inspired high contrast
- **Organic Systems**: Nature-inspired vibrancy
- **Brutalist Joy**: Bold, unexpected combinations
- **Concrete Poetry**: Monochromatic with accent
- **Midnight Library**: Deep, sophisticated blues
- **Autumn Manuscript**: Rich, warm autumnal

## Color Palettes

Each palette contains 5 colors plus a background color, curated for visual harmony.

## Geometric Compositions

The designer uses various geometric forms:
- Circles
- Rectangles
- Triangles
- Lines
- Arcs
- Polygons

---

## Classes

### CoverDesign

**Lines:** 92-96

Data class containing the generated cover result.

| Field | Type | Description |
|-------|------|-------------|
| image | Image.Image | Generated cover image |
| palette | dict | Color palette used |
| design_type | str | Type of geometric forms |

---

### CoverDesigner

**Lines:** 99-350

Random cover designer applying artistic design principles.

#### Constants

| Constant | Value | Description |
|----------|-------|-------------|
| DEFAULT_WIDTH | 1200 | Standard EPUB cover width |
| DEFAULT_HEIGHT | 1600 | Standard EPUB cover height |
| MARGIN | 80 | Text margin in pixels |

#### __init__

**Lines:** 105-115

Initialize cover designer.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| seed | int | No | None | Random seed for reproducibility |

```python
def __init__(self, seed: Optional[int] = None):
    if seed is not None:
        random.seed(seed)
    self._font_cache = {}
```

---

#### generate_cover

**Lines:** 120-155

Generate a random cover design.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| title | str | Yes | - | Book title to display |
| author | str | No | None | Author name |
| width | int | No | 1200 | Cover width in pixels |
| height | int | No | 1600 | Cover height in pixels |

| Return Type | Description |
|-------------|-------------|
| CoverDesign | Generated cover with image, palette, and design type |

```python
def generate_cover(
    self,
    title: str,
    author: Optional[str] = None,
    width: int = DEFAULT_WIDTH,
    height: int = DEFAULT_HEIGHT,
) -> CoverDesign:
    # Select random palette
    palette = random.choice(COLOR_PALETTES)
    
    # Create base image
    image = Image.new("RGB", (width, height), palette["bg"])
    draw = ImageDraw.Draw(image)
    
    # Select design type
    design_type = random.choice(GEOMETRIC_FORMS)
    
    # Apply composition based on design type
    self._apply_composition(draw, width, height, palette, design_type)
    
    # Add typography
    self._add_typography(draw, width, height, title, author, palette)
    
    return CoverDesign(
        image=image,
        palette=palette,
        design_type=design_type,
    )
```

---

## Functions

### generate_random_cover

**Lines:** 325-345

Convenience function to generate a random cover image.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| title | str | Yes | - | Book title to display |
| author | str | No | None | Author name |
| width | int | No | 1200 | Cover width in pixels |
| height | int | No | 1600 | Cover height in pixels |
| seed | int | No | None | Random seed for reproducibility |

| Return Type | Description |
|-------------|-------------|
| Image.Image | Generated cover image |

```python
def generate_random_cover(
    title: str,
    author: Optional[str] = None,
    width: int = 1200,
    height: int = 1600,
    seed: Optional[int] = None,
) -> Image.Image:
    designer = CoverDesigner(seed=seed)
    cover = designer.generate_cover(title, author, width, height)
    return cover.image
```

---

## Usage Example

```python
from web2epub.cover import CoverDesigner, generate_random_cover

# Using the class for more control
designer = CoverDesigner(seed=42)  # Reproducible results
cover = designer.generate_cover(
    title="My Book Title",
    author="Author Name",
    width=1200,
    height=1600
)
cover.image.save("cover.png")

# Using the convenience function
img = generate_random_cover("Another Book", "Another Author")
img.save("another_cover.png")

# Using with EPUBBuilder
from web2epub.epub import EPUBBuilder

builder = EPUBBuilder(metadata, chapters, images, generate_cover=True)
builder.write(Path("output.epub"))  # Cover is auto-generated
```
