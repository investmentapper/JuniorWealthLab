"""Draws the Junior Wealth Lab certificate as an image, and exports it as PNG or PDF.

No Streamlit code here. Fonts live in assets/fonts (SIL Open Font License).
If assets/signature.png exists, it is used as the founder's signature;
otherwise the founder's name is written in a script font.
"""

from __future__ import annotations

import datetime as dt
import io
import math
import os
import re
import secrets

from PIL import Image, ImageDraw, ImageFont

ORG = "Junior Wealth Lab"
PROGRAM = "Investing Foundations Program"
FOUNDER = "Aarush Malik"
FOUNDER_TITLE = "Founder, Junior Wealth Lab"

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "assets", "fonts")
SIGNATURE_PATH = os.path.join(HERE, "assets", "signature.png")

W, H = 3300, 2550   # US Letter, landscape, at 300 dpi
TEAL, CORAL, MINT, GREY = (49, 104, 121), (244, 122, 96), (127, 231, 220), (206, 215, 216)
INK, SOFT, PAPER = (31, 47, 51), (96, 112, 116), (253, 251, 246)

NAME_PATTERN = re.compile(r"^[^\W\d_]+(?:(?:\. ?|[ '\-])[^\W\d_]+)*\.?$")
MAX_NAME = 60


def clean_name(name: str) -> str:
    """Tidy and check a person's name for the certificate. Raises ValueError if it isn't valid."""
    name = " ".join((name or "").replace("\u2019", "'").replace("\u2018", "'").split())
    if not (2 <= len(name) <= MAX_NAME):
        raise ValueError(f"Names must be 2 to {MAX_NAME} characters.")
    if not NAME_PATTERN.match(name):
        raise ValueError("Use letters, spaces, hyphens, apostrophes and periods only.")
    return name


def new_certificate_id() -> str:
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"   # no 0/O or 1/I mix-ups
    code = "".join(secrets.choice(alphabet) for _ in range(8))
    return f"JWL-{code[:4]}-{code[4:]}"


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def _spaced(draw, center_x, y, text, font, fill, spacing):
    """Centered text with extra space between letters."""
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = center_x - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += w + spacing


def _centered(draw, y, text, font, fill):
    w = draw.textlength(text, font=font)
    draw.text(((W - w) / 2, y), text, font=font, fill=fill)


def _fit(draw, text, font_name, start, max_width, minimum=60):
    size = start
    while size > minimum:
        font = _font(font_name, size)
        if draw.textlength(text, font=font) <= max_width:
            return font
        size -= 4
    return _font(font_name, minimum)


def _circle_text(img, center, radius, text, font, fill, start_deg=-90):
    """Write text clockwise around a circle."""
    draw = ImageDraw.Draw(img)
    widths = [draw.textlength(ch, font=font) for ch in text]
    gap = max(0.0, (2 * math.pi * radius - sum(widths)) / len(text))   # spread evenly around the whole circle
    widths = [w + gap for w in widths]
    angle = math.radians(start_deg) - (widths[0] / 2) / radius
    for ch, w in zip(text, widths):
        half = (w / 2) / radius
        a = angle + half
        tile = Image.new("RGBA", (int(w) + 40, font.size + 40), (0, 0, 0, 0))
        ImageDraw.Draw(tile).text((20, 10), ch, font=font, fill=fill)
        tile = tile.rotate(-math.degrees(a) - 90, resample=Image.BICUBIC, expand=True)
        x = center[0] + radius * math.cos(a) - tile.width / 2
        y = center[1] + radius * math.sin(a) - tile.height / 2
        img.alpha_composite(tile, (int(x), int(y)))
        angle += 2 * half


def _seal(size: int) -> Image.Image:
    """The round 'passed' seal, drawn at 2x and scaled down for smooth edges."""
    s = size * 2
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = s // 2
    # scalloped edge
    points = []
    for i in range(72):
        a = 2 * math.pi * i / 72
        r = c - 4 if i % 2 == 0 else c - 26
        points.append((c + r * math.cos(a), c + r * math.sin(a)))
    d.polygon(points, fill=CORAL)
    d.ellipse([60, 60, s - 60, s - 60], fill=TEAL)
    d.ellipse([100, 100, s - 100, s - 100], outline=MINT, width=6)
    d.ellipse([210, 210, s - 210, s - 210], outline=MINT, width=4)
    _circle_text(img, (c, c), c - 158, "JUNIOR WEALTH LAB • INVESTING FOUNDATIONS • ",
                 _font("Cinzel-Bold.ttf", 52), (255, 255, 255, 255))
    big = _font("Cinzel-Bold.ttf", 150)
    small = _font("Lato-Bold.ttf", 52)
    for text, font, y in (("JWL", big, c - 150), ("FINAL EXAM", small, c + 32), ("PASSED", small, c + 96)):
        w = d.textlength(text, font=font)
        d.text((c - w / 2, y), text, font=font, fill=(255, 255, 255))
    return img.resize((size, size), Image.LANCZOS)


def _signature(max_w: int, max_h: int) -> Image.Image:
    if os.path.exists(SIGNATURE_PATH):
        sig = Image.open(SIGNATURE_PATH).convert("RGBA")
        sig.thumbnail((max_w, max_h), Image.LANCZOS)
        return sig
    font = _font("GreatVibes-Regular.ttf", 170)
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    w = int(probe.textlength(FOUNDER, font=font)) + 40
    img = Image.new("RGBA", (w, 260), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((20, 10), FOUNDER, font=font, fill=(24, 40, 80, 255))
    img.thumbnail((max_w, max_h), Image.LANCZOS)
    return img


def render_certificate(name: str, score_pct: int, issued: dt.date, cert_id: str | None = None) -> Image.Image:
    """score_pct is kept for the record; the certificate itself states the 85% passing bar."""
    name = clean_name(name)
    img = Image.new("RGBA", (W, H), PAPER + (255,))
    d = ImageDraw.Draw(img)

    # Soft mint wash at the top and bottom
    for i in range(260):
        alpha = int(55 * (1 - i / 260))
        d.line([(0, i), (W, i)], fill=MINT + (alpha,))
        d.line([(0, H - 1 - i), (W, H - 1 - i)], fill=MINT + (alpha,))
    img = Image.alpha_composite(Image.new("RGBA", (W, H), PAPER + (255,)), img)
    d = ImageDraw.Draw(img)

    # Borders: thick teal band, coral line, thin teal line
    d.rectangle([60, 60, W - 60, H - 60], outline=TEAL, width=30)
    d.rectangle([118, 118, W - 118, H - 118], outline=CORAL, width=7)
    d.rectangle([140, 140, W - 140, H - 140], outline=TEAL, width=3)
    for x, y in ((140, 140), (W - 140, 140), (140, H - 140), (W - 140, H - 140)):
        d.polygon([(x, y - 34), (x + 34, y), (x, y + 34), (x - 34, y)], fill=CORAL)
        d.polygon([(x, y - 16), (x + 16, y), (x, y + 16), (x - 16, y)], fill=PAPER)

    cx = W / 2
    # Header
    _spaced(d, cx, 300, "JUNIOR WEALTH LAB", _font("Cinzel-Bold.ttf", 104), TEAL, 18)
    d.line([(cx - 520, 455), (cx - 60, 455)], fill=CORAL, width=5)
    d.line([(cx + 60, 455), (cx + 520, 455)], fill=CORAL, width=5)
    d.polygon([(cx, 437), (cx + 18, 455), (cx, 473), (cx - 18, 455)], fill=CORAL)
    _spaced(d, cx, 520, "CERTIFICATE OF ACHIEVEMENT", _font("Lato-Bold.ttf", 58), CORAL, 16)

    # Body
    _centered(d, 720, "This certifies that", _font("LibreBaskerville-Italic.ttf", 58), SOFT)
    name_font = _fit(d, name, "LibreBaskerville-Bold.ttf", 170, 2500)
    nb = d.textbbox((0, 0), name, font=name_font)
    name_y = 905 - (nb[3] - nb[1]) // 2 - nb[1]
    _centered(d, name_y, name, name_font, INK)
    d.line([(cx - 1150, 1040), (cx + 1150, 1040)], fill=TEAL, width=4)

    body = _font("LibreBaskerville-Regular.ttf", 54)
    _centered(d, 1110, "has completed all 60 lessons of the", body, SOFT)
    _centered(d, 1200, PROGRAM, _font("LibreBaskerville-Bold.ttf", 74), TEAL)
    _centered(d, 1320, "and passed the Final Exam with a score of 85% or higher.", body, SOFT)

    # Bottom row: date, seal, signature
    line_y = 1960
    label = _font("Lato-Bold.ttf", 40)
    value = _font("LibreBaskerville-Regular.ttf", 62)
    left_c, right_c = 760, W - 760
    date_text = issued.strftime("%B %d, %Y").replace(" 0", " ")
    w = d.textlength(date_text, font=value)
    d.text((left_c - w / 2, line_y - 95), date_text, font=value, fill=INK)
    d.line([(left_c - 420, line_y), (left_c + 420, line_y)], fill=INK, width=4)
    _spaced(d, left_c, line_y + 30, "DATE AWARDED", label, SOFT, 6)

    sig = _signature(820, 300)
    img.alpha_composite(sig, (int(right_c - sig.width / 2), int(line_y - sig.height + 8)))
    d = ImageDraw.Draw(img)
    d.line([(right_c - 420, line_y), (right_c + 420, line_y)], fill=INK, width=4)
    _spaced(d, right_c, line_y + 30, FOUNDER.upper(), label, INK, 6)
    t = _font("Lato-Regular.ttf", 40)
    w = d.textlength(FOUNDER_TITLE, font=t)
    d.text((right_c - w / 2, line_y + 90), FOUNDER_TITLE, font=t, fill=SOFT)

    seal = _seal(560)
    img.alpha_composite(seal, (int(cx - seal.width / 2), 1610))
    d = ImageDraw.Draw(img)

    if cert_id:
        foot = _font("Lato-Regular.ttf", 34)
        _centered(d, H - 250, f"Certificate ID: {cert_id}", foot, SOFT)
    return img.convert("RGB")


def to_png(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def to_pdf(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, "PDF", resolution=300.0)
    return buf.getvalue()


def preview(img: Image.Image, width: int = 1100) -> bytes:
    small = img.copy()
    small.thumbnail((width, width), Image.LANCZOS)
    buf = io.BytesIO()
    small.save(buf, "PNG")
    return buf.getvalue()
