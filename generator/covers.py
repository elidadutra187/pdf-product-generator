"""
Cover Generator using Pillow
"""

from PIL import Image, ImageDraw, ImageFont
from typing import Optional, Tuple
import os


class CoverGenerator:
    """
    Generate product covers and thumbnails.

    Example:
        >>> cover = CoverGenerator(1600, 2400)
        >>> cover.add_title("The Ultimate Guide")
        >>> cover.add_subtitle("Everything you need to know")
        >>> cover.save("cover.png")
    """

    def __init__(
        self,
        width: int = 1600,
        height: int = 2400,
        background_color: str = "#1a1a2e",
        text_color: str = "#ffffff"
    ):
        """
        Initialize cover generator.

        Args:
            width: Cover width in pixels
            height: Cover height in pixels
            background_color: Background color (hex)
            text_color: Default text color (hex)
        """
        self.width = width
        self.height = height
        self.background_color = background_color
        self.text_color = text_color

        # Create base image
        self.image = Image.new('RGB', (width, height), background_color)
        self.draw = ImageDraw.Draw(self.image)

        # Track current Y position for text
        self.current_y = height // 3

    def _hex_to_rgb(self, hex_color: str) -> Tuple[int, int, int]:
        """Convert hex color to RGB tuple."""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

    def _get_font(self, size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
        """Get a font, falling back to default if custom not available."""
        try:
            # Try to use a nice font if available
            font_name = "arial.ttf" if not bold else "arialbd.ttf"
            return ImageFont.truetype(font_name, size)
        except OSError:
            try:
                return ImageFont.load_default(size=size)
            except TypeError:  # Compatibility with Pillow 10.0.
                return ImageFont.load_default()

    def _draw_wrapped(self, text, font_size, color, bold=False):
        """Fit readable, centered lines inside the title region."""
        if not isinstance(text, str) or not text.strip() or len(text) > 2000:
            raise ValueError('Cover text must contain 1-2000 characters.')
        if not isinstance(font_size, int) or isinstance(font_size, bool) or font_size <= 0:
            raise ValueError('Font size must be a positive integer.')
        max_width = self.width * .84
        available_height = self.height - max(40, self.height * .18) - self.current_y
        for size in range(font_size, 7, -1):
            font = self._get_font(size, bold=bold)
            lines = []; current = ''
            for word in text.split():
                candidate = (current + ' ' + word).strip()
                if current and self.draw.textlength(candidate, font=font) > max_width:
                    lines.append(current); current = word
                else:
                    current = candidate
            if current: lines.append(current)
            line_height = int(size * 1.35)
            if (max(self.draw.textlength(line, font=font) for line in lines) <= max_width
                    and len(lines) * line_height <= available_height):
                break
        else:
            raise ValueError('Text does not fit the cover; shorten it or enlarge the canvas.')
        for line in lines:
            bounds = self.draw.textbbox((0, 0), line, font=font)
            x = (self.width - (bounds[2] - bounds[0])) / 2 - bounds[0]
            self.draw.text((x, self.current_y - bounds[1]), line, font=font, fill=self._hex_to_rgb(color or self.text_color))
            self.current_y += line_height
        self.current_y += int(size * .4)

    def add_title(
        self,
        text: str,
        font_size: int = 72,
        color: Optional[str] = None
    ):
        """
        Add main title to cover.

        Args:
            text: Title text
            font_size: Font size in pixels
            color: Text color (hex, optional)
        """
        self._draw_wrapped(text, font_size, color, bold=True)

    def add_subtitle(
        self,
        text: str,
        font_size: int = 36,
        color: Optional[str] = None
    ):
        """
        Add subtitle to cover.

        Args:
            text: Subtitle text
            font_size: Font size in pixels
            color: Text color (hex, optional)
        """
        self._draw_wrapped(text, font_size, color)

    def add_author(
        self,
        name: str,
        font_size: int = 28,
        color: Optional[str] = None
    ):
        """
        Add author name (positioned at bottom).

        Args:
            name: Author name
            font_size: Font size in pixels
            color: Text color (hex, optional)
        """
        font = self._get_font(font_size)
        text_color = self._hex_to_rgb(color or self.text_color)

        bbox = self.draw.textbbox((0, 0), name, font=font)
        text_width = bbox[2] - bbox[0]
        x = (self.width - text_width) // 2
        y = self.height - 150  # Position near bottom

        self.draw.text((x, y), name, font=font, fill=text_color)

    def add_decorative_line(
        self,
        color: Optional[str] = None,
        width: int = 200,
        thickness: int = 3
    ):
        """Add a centered decorative line."""
        line_color = self._hex_to_rgb(color or self.text_color)
        x1 = (self.width - width) // 2
        x2 = x1 + width
        y = self.current_y

        self.draw.line([(x1, y), (x2, y)], fill=line_color, width=thickness)
        self.current_y += 40

    def save(self, output_path: str, format: str = "PNG"):
        """
        Save the cover image.

        Args:
            output_path: Output file path
            format: Image format (PNG, JPEG, etc.)
        """
        os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
        self.image.save(output_path, format)
        print(f"Cover saved: {output_path}")
        return output_path


if __name__ == "__main__":
    # Demo
    cover = CoverGenerator(
        width=1600,
        height=2400,
        background_color="#1a1a2e"
    )
    cover.add_title("The Ultimate Guide")
    cover.add_decorative_line()
    cover.add_subtitle("To Growth Marketing")
    cover.add_author("Elida Dutra")
    cover.save("output/demo_cover.png")
