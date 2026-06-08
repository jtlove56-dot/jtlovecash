"""
Digital debit card image generator for Jt Love Cash.
Generates a realistic-looking fictional card PNG using Pillow.
⚠️  Fictional card — not connected to any payment network.
"""

import os
import random
from PIL import Image, ImageDraw, ImageFont

CARD_W, CARD_H = 760, 460
CARDS_DIR = "frontend/static/images/cards"

# Color palette
RED_DARK   = (180, 0, 0)
RED_MID    = (220, 20, 20)
RED_BRIGHT = (255, 60, 60)
WHITE      = (255, 255, 255)
GOLD       = (255, 215, 100)
LIGHT_GRAY = (230, 230, 230, 80)
BLACK      = (0, 0, 0)


def _get_font(size: int, bold: bool = False):
    """Try system fonts, fall back to default."""
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def _draw_chip(draw: ImageDraw, x: int, y: int):
    """Draw a gold EMV chip."""
    chip_w, chip_h = 70, 55
    draw.rounded_rectangle([x, y, x + chip_w, y + chip_h], radius=8, fill=(200, 170, 50), outline=(160, 130, 20), width=2)
    # Chip lines
    mx = x + chip_w // 2
    my = y + chip_h // 2
    for offset in [-10, 0, 10]:
        draw.line([(x + 5, my + offset), (x + chip_w - 5, my + offset)], fill=(160, 130, 20), width=1)
    draw.line([(mx, y + 5), (mx, y + chip_h - 5)], fill=(160, 130, 20), width=1)


def _draw_contactless(draw: ImageDraw, x: int, y: int):
    """Draw contactless payment symbol."""
    for i, r in enumerate([18, 28, 38]):
        draw.arc([x - r, y - r, x + r, y + r], start=-60, end=60,
                 fill=(255, 255, 255, 180), width=3)


def generate_card_image(
    full_name: str,
    card_number: str,
    exp_month: str,
    exp_year: str,
    user_id: int,
) -> str:
    """
    Generate a debit card PNG and save it.
    Returns the file path.
    """
    os.makedirs(CARDS_DIR, exist_ok=True)
    output_path = os.path.join(CARDS_DIR, f"card_user_{user_id}.png")

    img = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # --- Background gradient effect (manual bands) ---
    for i in range(CARD_H):
        ratio = i / CARD_H
        r = int(RED_DARK[0] + (RED_MID[0] - RED_DARK[0]) * ratio)
        g = int(RED_DARK[1] + (RED_MID[1] - RED_DARK[1]) * ratio)
        b = int(RED_DARK[2] + (RED_MID[2] - RED_DARK[2]) * ratio)
        draw.line([(0, i), (CARD_W, i)], fill=(r, g, b))

    # Rounded rectangle mask
    mask = Image.new("L", (CARD_W, CARD_H), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle([0, 0, CARD_W, CARD_H], radius=30, fill=255)
    img.putalpha(mask)

    draw = ImageDraw.Draw(img)

    # --- Decorative circles ---
    draw.ellipse([500, -120, 900, 280], fill=(*RED_BRIGHT, 40))
    draw.ellipse([580, 200, 880, 500], fill=(*RED_DARK, 60))

    # --- Magnetic stripe (top) ---
    draw.rectangle([0, 55, CARD_W, 95], fill=(20, 20, 20, 200))

    # --- Bank name / logo ---
    font_logo = _get_font(28, bold=True)
    font_tagline = _get_font(13)
    draw.text((38, 18), "Jt Love Cash", font=font_logo, fill=WHITE)
    draw.text((38, 50), "DIGITAL BANK  •  EDUCATIONAL PROTOTYPE", font=font_tagline, fill=(255, 200, 200))

    # --- EMV Chip ---
    _draw_chip(draw, 42, 120)

    # --- Contactless symbol ---
    _draw_contactless(draw, 148, 148)

    # --- Card number ---
    font_number = _get_font(38, bold=True)
    parts = card_number.strip().split()
    formatted = "  ".join(parts) if len(parts) == 4 else card_number
    draw.text((42, 210), formatted, font=font_number, fill=WHITE)

    # --- Expiry ---
    font_label = _get_font(13)
    font_value = _get_font(20, bold=True)
    draw.text((42, 290), "VALID THRU", font=font_label, fill=LIGHT_GRAY)
    draw.text((42, 308), f"{exp_month}/{exp_year}", font=font_value, fill=WHITE)

    # --- CVV placeholder label ---
    draw.text((200, 290), "CVV", font=font_label, fill=LIGHT_GRAY)
    draw.text((200, 308), "•••", font=font_value, fill=WHITE)

    # --- Cardholder name ---
    font_name = _get_font(24, bold=True)
    display_name = full_name.upper()[:24]
    draw.text((42, 370), display_name, font=font_name, fill=WHITE)

    # --- VISA-style dual circles (fictional) ---
    draw.ellipse([640, 365, 700, 420], fill=(220, 180, 0, 220))
    draw.ellipse([670, 365, 730, 420], fill=(255, 60, 60, 200))
    font_net = _get_font(11, bold=True)
    draw.text((668, 425), "JtPAY", font=font_net, fill=(255, 220, 100))

    # --- Disclaimer watermark ---
    font_disc = _get_font(10)
    draw.text((42, 438), "FICTIONAL CARD — NOT FOR REAL TRANSACTIONS", font=font_disc, fill=(255, 180, 180, 180))

    # Save
    final = Image.new("RGB", (CARD_W, CARD_H), (0, 0, 0))
    final.paste(img, mask=img.split()[3])
    final.save(output_path, "PNG", quality=95)

    print(f"[Card] Generated card image: {output_path}")
    return output_path
