from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from scripts.logger import setup_logger
import re

logger = setup_logger()


def render_text_image(
    text: str,
    output_path: str,
    username: str = "@Hirely",
    width: int = 1080,
    height: int = 1920,
    font_path: str = None,
    base_font_size: int = 42,
    highlight_font_size: int = 64,
    username_font_size: int = 32
) -> bool:
    """
    Render Instagram-style image with semantic word highlighting.
    - Words wrapped in * * are highlighted (bigger)
    - Other words remain smaller
    - Clean centered layout
    """

    try:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        # === Canvas ===
        img = Image.new("RGB", (width, height), "#000000")
        draw = ImageDraw.Draw(img)

        # === Font loader ===
        def load_font(size):
            fonts = [
                font_path,
                "arial.ttf",
                "Arial.ttf",
                "/System/Library/Fonts/Helvetica.ttc",
                "/System/Library/Fonts/SFNSDisplay.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/usr/share/fonts/liberation/LiberationSans-Regular.ttf",
            ]
            for f in fonts:
                if not f:
                    continue
                try:
                    return ImageFont.truetype(f, size)
                except:
                    continue
            return ImageFont.load_default()

        base_font = load_font(base_font_size)
        highlight_font = load_font(highlight_font_size)

        max_width = width - 200
        line_spacing = 1.4

        # === Parse text into tokens ===
        tokens = parse_tokens(text)

        # === Build lines with wrapping ===
        lines = []
        current_line = []
        current_width = 0

        for token in tokens:
            font = highlight_font if token["highlight"] else base_font
            bbox = draw.textbbox((0, 0), token["text"] + " ", font=font)
            token_width = bbox[2] - bbox[0]

            if current_width + token_width <= max_width:
                current_line.append(token)
                current_width += token_width
            else:
                lines.append(current_line)
                current_line = [token]
                current_width = token_width

        if current_line:
            lines.append(current_line)

        # === Calculate total height ===
        line_heights = []
        for line in lines:
            max_height = max(
                draw.textbbox((0, 0), t["text"], font=highlight_font if t["highlight"] else base_font)[3]
                for t in line
            )
            line_heights.append(max_height * line_spacing)

        total_height = sum(line_heights)
        y = (height - total_height) // 2

        # === Draw lines ===
        for idx, line in enumerate(lines):
            line_width = sum(
                draw.textbbox((0, 0), t["text"] + " ", font=highlight_font if t["highlight"] else base_font)[2]
                for t in line
            )

            x = (width - line_width) // 2

            for token in line:
                font = highlight_font if token["highlight"] else base_font
                draw.text((x, y), token["text"], font=font, fill="#FFFFFF")
                bbox = draw.textbbox((0, 0), token["text"] + " ", font=font)
                x += bbox[2]

            y += line_heights[idx]

        # === Username ===
        username_font = load_font(username_font_size)
        draw.text(
            (80, height - 80 - username_font_size),
            username,
            font=username_font,
            fill="#FFFFFF"
        )

        img.save(output_path, quality=95)
        logger.info(f"✅ Rendered highlighted image: {output_path}")
        return True

    except Exception as e:
        logger.error(f"❌ Render failed: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False


def parse_tokens(text):
    """
    Parse text and detect *highlighted* words.
    Example:
    "Build *BETTER* products" →
    [
      {"text": "Build", "highlight": False},
      {"text": "BETTER", "highlight": True},
      {"text": "products", "highlight": False}
    ]
    """
    tokens = []
    parts = re.split(r"(\*[^*]+\*)", text)

    for part in parts:
        if part.startswith("*") and part.endswith("*"):
            tokens.append({
                "text": part.strip("*"),
                "highlight": True
            })
        else:
            for word in part.split():
                tokens.append({
                    "text": word,
                    "highlight": False
                })

    return tokens
