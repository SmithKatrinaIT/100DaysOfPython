"""Image helpers."""
from pathlib import Path

from PIL import Image, ImageTk


def load_header_banner(image_path: str | Path, target_height: int = 56,
                       tolerance: int = 25) -> ImageTk.PhotoImage:
    """Converts the background to transparent, crops whitespace, and scales to target_height."""
    img = Image.open(image_path).convert("RGBA")
    pixels = img.load()
    width, height = img.size

    # Sample the top-left pixel as the background color to remove
    bg_r, bg_g, bg_b, _ = pixels[0, 0]

    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if (
                abs(r - bg_r) <= tolerance
                and abs(g - bg_g) <= tolerance
                and abs(b - bg_b) <= tolerance
            ):
                pixels[x, y] = (r, g, b, 0)

    # Trim empty transparent margins so target_height applies directly to the graphic
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)

    # Scale proportionally to target_height
    aspect_ratio = img.width / img.height
    new_width = int(target_height * aspect_ratio)
    img = img.resize((new_width, target_height), Image.Resampling.LANCZOS)

    return ImageTk.PhotoImage(img)
