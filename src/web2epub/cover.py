"""
Random cover designer for EPUB files.

Generates aesthetically pleasing covers using design principles:
- Color theory and harmonious palettes
- Geometric forms and composition
- Typography as visual elements
- Spatial hierarchy and balance

Applies design philosophy from canvas-design skill to create
unique, museum-quality covers for each EPUB.
"""

import random
from dataclasses import dataclass
from typing import List, Tuple, Optional
from PIL import Image, ImageDraw, ImageFont


# Design philosophy: Color palettes based on artistic movements
# Each palette follows principles of color harmony
COLOR_PALETTES = [
    # "Chromatic Silence" - Bold primaries with restraint
    {
        "name": "chromatic_silence",
        "colors": [
            (220, 53, 69),    # Bold red
            (13, 110, 253),   # Deep blue
            (255, 193, 7),    # Golden yellow
            (25, 135, 84),    # Forest green
            (33, 37, 41),     # Near black
        ],
        "bg": (250, 250, 250),
    },
    # "Analog Meditation" - Warm, muted earth tones
    {
        "name": "analog_meditation",
        "colors": [
            (139, 90, 43),    # Warm brown
            (205, 133, 63),   # Tan
            (245, 245, 220),  # Beige
            (85, 107, 47),    # Olive green
            (47, 79, 79),     # Dark slate
        ],
        "bg": (245, 240, 235),
    },
    # "Geometric Silence" - Swiss-inspired high contrast
    {
        "name": "geometric_silence",
        "colors": [
            (0, 0, 0),        # Pure black
            (255, 255, 255),  # Pure white
            (220, 20, 60),    # Crimson
            (70, 130, 180),   # Steel blue
            (255, 215, 0),   # Gold
        ],
        "bg": (240, 240, 245),
    },
    # "Organic Systems" - Nature-inspired vibrancy
    {
        "name": "organic_systems",
        "colors": [
            (34, 139, 34),    # Forest green
            (72, 209, 204),   # Medium turquoise
            (255, 127, 80),   # Coral
            (138, 43, 226),   # Blue violet
            (255, 248, 220),  # Cornsilk
        ],
        "bg": (250, 250, 245),
    },
    # "Brutalist Joy" - Bold, unexpected combinations
    {
        "name": "brutalist_joy",
        "colors": [
            (255, 0, 255),    # Magenta
            (0, 255, 255),    # Cyan
            (255, 165, 0),    # Orange
            (50, 50, 50),     # Charcoal
            (255, 255, 0),    # Yellow
        ],
        "bg": (30, 30, 35),
    },
    # "Concrete Poetry" - Monochromatic with accent
    {
        "name": "concrete_poetry",
        "colors": [
            (64, 64, 64),     # Dark gray
            (128, 128, 128),  # Medium gray
            (192, 192, 192),  # Light gray
            (255, 99, 71),    # Tomato red accent
            (245, 245, 245),  # Off white
        ],
        "bg": (45, 45, 48),
    },
    # "Midnight Library" - Deep, sophisticated blues
    {
        "name": "midnight_library",
        "colors": [
            (0, 30, 60),      # Deep navy
            (25, 25, 112),    # Midnight blue
            (70, 130, 180),   # Steel blue
            (176, 196, 222),  # Light steel blue
            (255, 250, 240),  # Floral white
        ],
        "bg": (10, 15, 30),
    },
    # "Autumn Manuscript" - Rich, warm autumnal
    {
        "name": "autumn_manuscript",
        "colors": [
            (139, 69, 19),    # Saddle brown
            (178, 34, 34),    # Firebrick
            (218, 165, 32),   # Golden rod
            (85, 107, 47),    # Olive
            (245, 245, 240),  # White smoke
        ],
        "bg": (250, 245, 235),
    },
    # "Elegant Minimal" - Clean and sophisticated
    {
        "name": "elegant_minimal",
        "colors": [
            (45, 45, 48),     # Charcoal
            (200, 200, 200),  # Silver
            (100, 100, 100),  # Gray
            (220, 220, 220),  # Light gray
            (80, 80, 85),     # Dark silver
        ],
        "bg": (255, 255, 255),
    },
    # "Warm Gradient" - Soft and inviting
    {
        "name": "warm_gradient",
        "colors": [
            (255, 160, 122),  # Salmon
            (255, 218, 185),  # Peach
            (240, 230, 140),  # Khaki
            (230, 230, 250),  # Lavender
            (119, 136, 153),  # Light slate
        ],
        "bg": (253, 245, 230),
    },
]


# Design element types for composition - more sophisticated
COMPOSITION_STYLES = [
    "minimal_bold",
    "layered_gradients",
    "geometric_abstract",
    "diagonal_flow",
    "centered_symmetry",
    "asymmetric_balance",
    "radial_focus",
    "horizontal_bands",
]


@dataclass
class CoverDesign:
    """Generated cover design result."""
    image: Image.Image
    palette: dict
    design_type: str


class CoverDesigner:
    """
    Random cover designer applying artistic design principles.
    
    Creates unique, aesthetically pleasing EPUB covers using:
    - Curated color palettes from artistic movements
    - Sophisticated composition techniques
    - Typography as visual element
    - Spatial hierarchy and balance
    
    ## Usage Example
    
    ```python
    designer = CoverDesigner()
    cover = designer.generate_cover(
        title="My Book Title",
        author="Author Name",
        width=1200,
        height=1600
    )
    cover.image.save("cover.png")
    ```
    
    | Method | Description |
    |--------|-------------|
    | generate_cover() | Generate a random cover design |
    | _apply_composition() | Apply sophisticated composition |
    | _add_typography() | Add title/author text |
    """
    
    # Standard EPUB cover dimensions (portrait)
    DEFAULT_WIDTH = 1200
    DEFAULT_HEIGHT = 1600
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialize cover designer.
        
        | Parameter | Type | Required | Default | Description |
        |-----------|------|----------|---------|-------------|
        | seed | int | No | None | Random seed for reproducibility |
        """
        if seed is not None:
            random.seed(seed)
        self._font_cache = {}
    
    def generate_cover(
        self,
        title: str,
        author: Optional[str] = None,
        width: int = DEFAULT_WIDTH,
        height: int = DEFAULT_HEIGHT,
    ) -> CoverDesign:
        """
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
        """
        # Select random palette
        palette = random.choice(COLOR_PALETTES)
        
        # Create base image
        image = Image.new("RGB", (width, height), palette["bg"])
        draw = ImageDraw.Draw(image)
        
        # Select composition style
        design_type = random.choice(COMPOSITION_STYLES)
        
        # Apply sophisticated composition
        self._apply_composition(draw, width, height, palette, design_type)
        
        # Add typography
        self._add_typography(draw, width, height, title, author, palette)
        
        return CoverDesign(
            image=image,
            palette=palette,
            design_type=design_type,
        )
    
    def _apply_composition(
        self,
        draw: ImageDraw.ImageDraw,
        width: int,
        height: int,
        palette: dict,
        design_type: str,
    ) -> None:
        """Apply sophisticated composition to cover."""
        colors = palette["colors"]
        
        if design_type == "minimal_bold":
            self._draw_minimal_bold(draw, width, height, colors)
        elif design_type == "layered_gradients":
            self._draw_layered_gradients(draw, width, height, colors)
        elif design_type == "geometric_abstract":
            self._draw_geometric_abstract(draw, width, height, colors)
        elif design_type == "diagonal_flow":
            self._draw_diagonal_flow(draw, width, height, colors)
        elif design_type == "centered_symmetry":
            self._draw_centered_symmetry(draw, width, height, colors)
        elif design_type == "asymmetric_balance":
            self._draw_asymmetric_balance(draw, width, height, colors)
        elif design_type == "radial_focus":
            self._draw_radial_focus(draw, width, height, colors)
        elif design_type == "horizontal_bands":
            self._draw_horizontal_bands(draw, width, height, colors)
    
    def _draw_minimal_bold(self, draw, width, height, colors):
        """Minimal design with bold accent shape."""
        # Draw a large bold shape on one side
        accent_color = colors[0]
        shape_type = random.choice(["rect", "circle"])
        
        if shape_type == "rect":
            # Large rectangle covering 40% of the cover
            draw.rectangle([0, 0, width * 0.4, height], fill=accent_color)
        else:
            # Large circle
            cx, cy = width * 0.25, height * 0.5
            r = height * 0.4
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=accent_color)
        
        # Add subtle decorative line
        if len(colors) > 2:
            line_color = colors[2]
            draw.line([width * 0.45, height * 0.3, width * 0.95, height * 0.3], 
                     fill=line_color, width=3)
    
    def _draw_layered_gradients(self, draw, width, height, colors):
        """Layered color blocks creating depth."""
        # Create gradient-like layered rectangles
        n_layers = 4
        for i in range(n_layers):
            y_start = int(height * i / n_layers)
            y_end = int(height * (i + 1) / n_layers)
            color = colors[i % len(colors)]
            # Gradually change opacity simulation by blending
            draw.rectangle([0, y_start, width, y_end], fill=color)
        
        # Add horizontal accent line
        if len(colors) > 3:
            draw.line([0, height * 0.7, width * 0.6, height * 0.7], 
                     fill=colors[-1], width=8)
    
    def _draw_geometric_abstract(self, draw, width, height, colors):
        """Abstract geometric composition."""
        # Draw overlapping shapes
        n_shapes = 5
        for i in range(n_shapes):
            x = random.randint(0, int(width * 0.7))
            y = random.randint(0, int(height * 0.7))
            size = random.randint(100, 400)
            color = colors[i % len(colors)]
            
            shape = random.choice(["circle", "rect", "triangle"])
            if shape == "circle":
                draw.ellipse([x, y, x + size, y + size], fill=color)
            elif shape == "rect":
                draw.rectangle([x, y, x + size, y + size * 0.6], fill=color)
            else:
                draw.polygon([(x, y + size), (x + size/2, y), (x + size, y + size)], fill=color)
        
        # Add connecting lines
        if len(colors) > 2:
            for _ in range(3):
                x1, y1 = random.randint(0, width), random.randint(0, height)
                x2, y2 = random.randint(0, width), random.randint(0, height)
                draw.line([x1, y1, x2, y2], fill=colors[1], width=2)
    
    def _draw_diagonal_flow(self, draw, width, height, colors):
        """Diagonal flowing design."""
        # Draw diagonal stripes
        n_stripes = 8
        stripe_width = height // n_stripes
        
        for i in range(n_stripes):
            y = i * stripe_width
            offset = random.randint(-50, 50)
            color = colors[i % len(colors)]
            
            # Draw diagonal rectangle
            points = [
                (-50 + offset, y),
                (width + 50 + offset, y),
                (width + 50 + offset - stripe_width, y + stripe_width),
                (-50 + offset - stripe_width, y + stripe_width),
            ]
            draw.polygon(points, fill=color)
    
    def _draw_centered_symmetry(self, draw, width, height, colors):
        """Centered symmetric design."""
        cx, cy = width // 2, height // 2
        
        # Draw concentric shapes
        n_rings = 4
        for i in range(n_rings):
            radius = int(height * 0.4 * (i + 1) / n_rings)
            color = colors[i % len(colors)]
            draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], 
                        outline=color, width=4)
        
        # Add center accent
        if len(colors) > 1:
            r = int(height * 0.15)
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colors[0])
    
    def _draw_asymmetric_balance(self, draw, width, height, colors):
        """Asymmetric but balanced composition."""
        # Large shape on left
        accent = colors[0]
        draw.ellipse([0, height * 0.2, width * 0.5, height * 0.8], fill=accent)
        
        # Smaller shapes on right for balance
        for i in range(3):
            x = int(width * 0.6 + i * width * 0.12)
            y = int(height * 0.3 + i * height * 0.15)
            size = int(height * 0.15)
            color = colors[(i + 1) % len(colors)]
            draw.ellipse([x, y, x + size, y + size], fill=color)
        
        # Vertical accent line
        if len(colors) > 2:
            draw.line([width * 0.55, 0, width * 0.55, height], fill=colors[2], width=2)
    
    def _draw_radial_focus(self, draw, width, height, colors):
        """Radial design focusing to center."""
        cx, cy = width // 2, height // 2
        
        # Draw rays emanating from center
        n_rays = 12
        for i in range(n_rays):
            angle1 = (2 * 3.14159 * i / n_rays) - 0.1
            angle2 = (2 * 3.14159 * i / n_rays) + 0.1
            
            x1 = cx + int(height * 0.5 * (1 if random.random() > 0.3 else 0.7) * (1 if random.random() > 0.5 else -1) * abs(0.5 + 0.5 * (i % 2) / n_rays))
            y1 = cy + int(height * 0.5 * (1 if random.random() > 0.3 else 0.7) * (1 if random.random() > 0.5 else -1) * abs(0.5 + 0.5 * ((i + 1) % 2) / n_rays))
            
            x2 = cx + int(height * 0.8 * (1 if random.random() > 0.3 else 0.7) * (1 if random.random() > 0.5 else -1) * abs(0.5 + 0.5 * (i % 2) / n_rays))
            y2 = cy + int(height * 0.8 * (1 if random.random() > 0.3 else 0.7) * (1 if random.random() > 0.5 else -1) * abs(0.5 + 0.5 * ((i + 1) % 2) / n_rays))
            
            color = colors[i % len(colors)]
            draw.line([x1, y1, x2, y2], fill=color, width=6)
        
        # Center circle
        r = int(height * 0.1)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colors[0])
    
    def _draw_horizontal_bands(self, draw, width, height, colors):
        """Horizontal band composition."""
        n_bands = 5
        band_height = height // n_bands
        
        for i in range(n_bands):
            y = i * band_height
            color = colors[i % len(colors)]
            draw.rectangle([0, y, width, y + band_height], fill=color)
        
        # Add wave/curve through bands
        if len(colors) > 2:
            points = []
            for i in range(width // 20 + 1):
                x = i * 20
                y = height // 2 + int(50 * (1 if i % 2 == 0 else -1))
                points.append((x, y))
            
            draw.line(points[:width // 20], fill=colors[-1], width=3)
    
    def _add_typography(
        self,
        draw: ImageDraw.ImageDraw,
        width: int,
        height: int,
        title: str,
        author: Optional[str],
        palette: dict,
    ) -> None:
        """
        Add typography to cover.
        
        Creates professional book cover typography with proper hierarchy.
        """
        # Determine text color based on background
        bg_color = palette["bg"]
        bg_brightness = sum(bg_color) / 3
        text_color = (30, 30, 30) if bg_brightness > 128 else (250, 250, 250)
        
        # Prepare title - truncate if too long
        display_title = title[:40] + "..." if len(title) > 40 else title
        
        # Calculate positions - lower third for title, bottom for author
        title_y = int(height * 0.65)
        author_y = int(height * 0.78)
        
        # Get appropriate font size based on title length
        if len(display_title) > 30:
            title_font_size = 36
        elif len(display_title) > 20:
            title_font_size = 42
        else:
            title_font_size = 48
        
        # Draw title with simple but elegant approach
        # Use different drawing approach for better visuals
        try:
            # Try to use a larger font
            title_bbox = draw.textbbox((0, 0), display_title)
            title_width = title_bbox[2] - title_bbox[0]
            
            # Center the text
            x = (width - title_width) // 2
            draw.text((x, title_y), display_title, fill=text_color)
        except Exception:
            # Fallback
            draw.text((width // 2, title_y), display_title, fill=text_color)
        
        # Add author if provided
        if author:
            display_author = author[:30] + "..." if len(author) > 30 else author
            try:
                author_bbox = draw.textbbox((0, 0), display_author)
                author_width = author_bbox[2] - author_bbox[0]
                x = (width - author_width) // 2
                draw.text((x, author_y), display_author, fill=text_color)
            except Exception:
                draw.text((width // 2, author_y), display_author, fill=text_color)


def generate_random_cover(
    title: str,
    author: Optional[str] = None,
    width: int = 1200,
    height: int = 1600,
    seed: Optional[int] = None,
) -> Image.Image:
    """
    Generate a random cover image.
    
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
    """
    designer = CoverDesigner(seed=seed)
    cover = designer.generate_cover(title, author, width, height)
    return cover.image
