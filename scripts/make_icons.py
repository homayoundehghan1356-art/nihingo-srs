#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""آیکون‌های لانچر «مرور ژاپنی» را با Pillow می‌سازد (آیکون قدیمی + لایهٔ جلویی adaptive)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "nihongo-apk" / "app" / "src" / "main" / "res"

FONT_CANDIDATES = [
    "/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.ttf",
    "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
]

def find_font():
    for f in FONT_CANDIDATES:
        if Path(f).exists():
            return f
    raise SystemExit("فونت CJK برای گلیف 語 پیدا نشد")

FONT = find_font()
TOP = (51, 115, 170)      # #3373AA
BOTTOM = (21, 55, 90)     # #15375A
ACCENT = (200, 69, 47)    # #C8452F


def gradient(size):
    img = Image.new("RGB", (size, size), TOP)
    px = img.load()
    for y in range(size):
        t = y / max(1, size - 1)
        # diagonal-ish blend
        for x in range(size):
            tt = (t * 0.8 + (x / max(1, size - 1)) * 0.2)
            r = int(TOP[0] + (BOTTOM[0] - TOP[0]) * tt)
            g = int(TOP[1] + (BOTTOM[1] - TOP[1]) * tt)
            b = int(TOP[2] + (BOTTOM[2] - TOP[2]) * tt)
            px[x, y] = (r, g, b)
    return img


def draw_glyph(img, size, scale=0.56, offset_y=0.02, accent=True):
    """روی تصویر شفاف یا رنگی، گلیف 語 و نقطهٔ شنگرفی را می‌کشد."""
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT, int(size * scale))
    text = "語"
    box = d.textbbox((0, 0), text, font=font)
    w, h = box[2] - box[0], box[3] - box[1]
    x = (size - w) / 2 - box[0]
    y = (size - h) / 2 - box[1] + int(size * offset_y)
    # سایهٔ ملایم
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.text((x + size * 0.012, y + size * 0.02), text, font=font, fill=(0, 0, 0, 110))
    shadow = shadow.filter(ImageFilter.GaussianBlur(max(1, size * 0.02)))
    img.alpha_composite(shadow) if img.mode == "RGBA" else img.paste(shadow, (0, 0), shadow)
    d.text((x, y), text, font=font, fill=(255, 252, 245, 255) if img.mode == "RGBA" else (255, 252, 245))
    if accent:
        r = size * 0.06
        cx, cy = size * 0.765, size * 0.235
        dot = Image.new("RGBA", img.size, (0, 0, 0, 0))
        dd = ImageDraw.Draw(dot)
        dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ACCENT + (255,))
        img.alpha_composite(dot) if img.mode == "RGBA" else img.paste(dot, (0, 0), dot)
    return img


def rounded_mask(size, radius_frac=0.225):
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    r = int(size * radius_frac)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=r, fill=255)
    return m


def circle_mask(size):
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([0, 0, size - 1, size - 1], fill=255)
    return m


def legacy_icon(size, round_=False):
    base = gradient(size).convert("RGBA")
    # حلقهٔ نازک تزئینی
    ring = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    pad = size * 0.085
    rd.ellipse([pad, pad, size - pad, size - pad], outline=(255, 255, 255, 46), width=max(1, int(size * 0.012)))
    base.alpha_composite(ring)
    draw_glyph(base, size, scale=0.56, offset_y=0.015, accent=True)
    mask = circle_mask(size) if round_ else rounded_mask(size)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(base, (0, 0), mask)
    return out


def foreground(size):
    fg = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw_glyph(fg, size, scale=0.46, offset_y=0.01, accent=True)
    return fg


DENSITIES = {"mdpi": 1.0, "hdpi": 1.5, "xhdpi": 2.0, "xxhdpi": 3.0, "xxxhdpi": 4.0}

for name, mult in DENSITIES.items():
    d = RES / ("mipmap-" + name)
    d.mkdir(parents=True, exist_ok=True)
    legacy = legacy_icon(int(48 * mult), False)
    legacy.save(d / "ic_launcher.png")
    legacy_icon(int(48 * mult), True).save(d / "ic_launcher_round.png")
    foreground(int(108 * mult)).save(d / "ic_launcher_foreground.png")

# تصویر پیش‌نمایش برای گزارش
preview = legacy_icon(256, False)
preview.save(ROOT / "web-src" / "icon-preview-256.png")
print("icons written to", RES)
