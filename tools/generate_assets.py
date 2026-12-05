#!/usr/bin/env python3
import math
import shutil
import struct
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
AIROOTFS = ROOT / "archiso" / "airootfs"
FONT_PATH = AIROOTFS / "usr" / "share" / "fonts" / "TTF" / "Doto-Variable.ttf"
BG_DIR = AIROOTFS / "usr" / "share" / "backgrounds" / "nothingarch"
PLYMOUTH_DIR = AIROOTFS / "usr" / "share" / "plymouth" / "themes" / "nothingarch"
GRUB_SYS_DIR = AIROOTFS / "usr" / "share" / "grub" / "themes" / "nothingarch"
GRUB_ISO_DIR = ROOT / "archiso" / "grub" / "themes" / "nothingarch"
SDDM_ASSETS_DIR = AIROOTFS / "usr" / "share" / "sddm" / "themes" / "nothingarch" / "assets"
ICON_DIR = AIROOTFS / "usr" / "share" / "icons" / "nothingarch"
SVG_DIR = ICON_DIR / "svg"
SOUNDS_DIR = AIROOTFS / "usr" / "share" / "sounds" / "nothingarch" / "stereo"
PREVIEW_ASSETS_DIR = ROOT / "preview" / "assets"

RED = (215, 25, 33)


def load_doto(size: int, weight: int = 850, roundness: int = 100) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(FONT_PATH), size)
    try:
        font.set_variation_by_axes([roundness, weight])
    except Exception:
        pass
    return font


def add_subtle_grain(img: Image.Image, strength: float = 4.2, seed: int = 42) -> Image.Image:
    arr = np.asarray(img.convert("RGB"), dtype=np.float32)
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, strength, (arr.shape[0], arr.shape[1], 1)).astype(np.float32)
    out = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(out, mode="RGB")


def draw_liquid_glass_wallpaper(width: int, height: int, dark: bool, out_path: Path):
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = xx / float(width)
    ny = yy / float(height)

    if dark:
        base = np.zeros((height, width, 3), dtype=np.float32)
        base[:, :, 0] = 8.0 + 10.0 * (1.0 - ny)
        base[:, :, 1] = 9.0 + 11.0 * (1.0 - ny)
        base[:, :, 2] = 13.0 + 16.0 * (1.0 - ny)

        blobs = [
            (0.62, 0.48, 0.30, 0.36, (186.0, 22.0, 32.0), 0.72),
            (0.24, 0.34, 0.34, 0.38, (96.0, 118.0, 152.0), 0.48),
            (0.78, 0.24, 0.28, 0.32, (200.0, 206.0, 222.0), 0.30),
            (0.46, 0.78, 0.36, 0.28, (64.0, 74.0, 96.0), 0.42),
            (0.14, 0.80, 0.26, 0.28, (150.0, 24.0, 34.0), 0.32),
        ]
        for cx, cy, rx, ry, col, gain in blobs:
            d2 = ((nx - cx) / rx) ** 2 + ((ny - cy) / ry) ** 2
            w = np.exp(-1.65 * d2) * gain
            for c in range(3):
                base[:, :, c] += col[c] * w

        ribbon = np.exp(-(((ny - 0.52 + 0.14 * np.sin(nx * 4.4 - 0.5)) / 0.085) ** 2))
        base[:, :, 0] += 84.0 * ribbon
        base[:, :, 1] += 88.0 * ribbon
        base[:, :, 2] += 102.0 * ribbon

        spec = np.exp(-(((ny - 0.49 + 0.14 * np.sin(nx * 4.4 - 0.5)) / 0.016) ** 2))
        base[:, :, 0] += 110.0 * spec
        base[:, :, 1] += 114.0 * spec
        base[:, :, 2] += 126.0 * spec
    else:
        base = np.zeros((height, width, 3), dtype=np.float32)
        base[:, :, 0] = 228.0 + 16.0 * (1.0 - ny)
        base[:, :, 1] = 230.0 + 15.0 * (1.0 - ny)
        base[:, :, 2] = 235.0 + 14.0 * (1.0 - ny)

        blobs = [
            (0.64, 0.50, 0.28, 0.34, (226.0, 62.0, 70.0), 0.34),
            (0.24, 0.36, 0.36, 0.38, (176.0, 192.0, 218.0), 0.42),
            (0.80, 0.22, 0.26, 0.30, (255.0, 255.0, 255.0), 0.55),
            (0.38, 0.78, 0.34, 0.26, (192.0, 198.0, 210.0), 0.36),
        ]
        for cx, cy, rx, ry, col, gain in blobs:
            d2 = ((nx - cx) / rx) ** 2 + ((ny - cy) / ry) ** 2
            w = np.exp(-1.55 * d2) * gain
            for c in range(3):
                base[:, :, c] = base[:, :, c] * (1.0 - w) + col[c] * w

        ribbon = np.exp(-(((ny - 0.52 + 0.14 * np.sin(nx * 4.4 - 0.5)) / 0.075) ** 2)) * 0.48
        for c in range(3):
            base[:, :, c] = base[:, :, c] * (1.0 - ribbon) + 255.0 * ribbon

    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    d = ImageDraw.Draw(img)
    num_col = (165, 170, 184, 210) if dark else (86, 90, 102, 210)
    d.text((int(width * 0.942), int(height * 0.916)), "01", font=load_doto(max(24, int(height * 0.028)), 750, 100), fill=num_col)
    final_img = add_subtle_grain(img, strength=3.0 if dark else 2.2, seed=501 if dark else 502)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(out_path, "PNG", optimize=True)


def draw_shapes_wallpaper(width: int, height: int, dark: bool, out_path: Path):
    if dark:
        bg_col = (10, 11, 13)
        sq_col = (44, 46, 52, 255)
        arch_top = (108, 112, 120, 255)
        arch_bot = (34, 36, 42, 255)
        red_col = (188, 22, 30, 255)
        hairline = (16, 17, 20, 210)
        hairline_light = (92, 96, 106, 150)
        num_col = (132, 136, 146, 255)
    else:
        bg_col = (232, 233, 236)
        sq_col = (196, 198, 204, 255)
        arch_top = (146, 150, 158, 255)
        arch_bot = (206, 208, 214, 255)
        red_col = (210, 24, 33, 255)
        hairline = (230, 231, 234, 210)
        hairline_light = (140, 144, 154, 160)
        num_col = (88, 92, 102, 255)

    img = Image.new("RGBA", (width, height), bg_col + (255,))
    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    if dark:
        gd.ellipse((int(width * 0.05), int(height * 0.36), int(width * 0.44), int(height * 0.96)), fill=(48, 54, 68, 120))
        gd.ellipse((int(width * 0.50), int(height * 0.24), int(width * 0.94), int(height * 0.88)), fill=(58, 28, 34, 110))
    else:
        gd.ellipse((int(width * 0.50), int(height * 0.24), int(width * 0.94), int(height * 0.88)), fill=(255, 255, 255, 130))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(radius=width * 0.06)))

    shapes = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shapes)
    sq_x1, sq_y1 = int(width * 0.23), int(height * 0.295)
    sq_x2, sq_y2 = int(width * 0.44), int(height * 0.705)
    sd.rounded_rectangle((sq_x1, sq_y1, sq_x2, sq_y2), radius=int(width * 0.020), fill=sq_col)

    rc_cx, rc_cy, rc_r = int(width * 0.558), int(height * 0.500), int(height * 0.205)
    sd.pieslice((rc_cx - rc_r, rc_cy - rc_r, rc_cx + rc_r, rc_cy + rc_r), start=90, end=270, fill=red_col)

    ax1, ay1 = int(width * 0.562), int(height * 0.280)
    ax2, ay2 = int(width * 0.935), int(height * 0.720)
    arch_mid = int(height * 0.440)
    sd.rounded_rectangle((ax1, ay1, ax2, ay2), radius=int(height * 0.145), fill=arch_bot)

    cap = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cap)
    cd.rounded_rectangle((ax1, ay1, ax2, ay2), radius=int(height * 0.145), fill=arch_top)
    mask = Image.new("L", (width, height), 0)
    ImageDraw.Draw(mask).rectangle((ax1, ay1, ax2, arch_mid), fill=255)
    shapes.paste(cap, (0, 0), mask)

    arr_s = np.array(shapes, dtype=np.float32)
    y_start = int(height * 0.46)
    y_end = int(height * 0.74)
    ys = np.arange(height, dtype=np.float32)
    span = np.clip((ys - y_start) / max(1.0, float(y_end - y_start)), 0.0, 1.0)
    arr_s[:, ax1:ax2 + 1, 3] *= (1.0 - (span ** 1.45))[:, None]
    shapes = Image.fromarray(np.clip(arr_s, 0, 255).astype(np.uint8), mode="RGBA")
    img.alpha_composite(shapes)

    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    lw = max(2, width // 960)
    od.line((int(width * 0.508), rc_cy, int(width * 0.558), rc_cy), fill=hairline, width=lw)
    cx_cross = int(width * 0.635)
    od.line((cx_cross, int(height * 0.395), cx_cross, int(height * 0.605)), fill=hairline, width=lw)
    od.line((int(width * 0.578), rc_cy, int(width * 0.692), rc_cy), fill=hairline, width=lw)
    rx = int(width * 0.985)
    od.line((rx, int(height * 0.405), rx, int(height * 0.595)), fill=hairline_light, width=lw)
    od.line((int(width * 0.955), rc_cy, width, rc_cy), fill=hairline_light, width=lw)
    od.text((int(width * 0.942), int(height * 0.916)), "02", font=load_doto(max(24, int(height * 0.028)), 750, 100), fill=num_col)
    img.alpha_composite(overlay)

    final_img = add_subtle_grain(img, strength=4.5 if dark else 3.0, seed=101 if dark else 202)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(out_path, "PNG", optimize=True)


def draw_dot_arc(draw: ImageDraw.ImageDraw, cx: float, cy: float, radius: float, start_deg: float, end_deg: float, step_deg: float, dot_r: float, color: tuple):
    angle = start_deg
    while angle <= end_deg + 0.001:
        rad = math.radians(angle)
        x = cx + radius * math.cos(rad)
        y = cy + radius * math.sin(rad)
        draw.ellipse((x - dot_r, y - dot_r, x + dot_r, y + dot_r), fill=color)
        angle += step_deg


def draw_thick_arc(img: Image.Image, cx: float, cy: float, radius: float, thickness: float, start_deg: float, end_deg: float, color: tuple, glow: bool = False):
    layer = Image.new("RGBA", img.size, (color[0], color[1], color[2], 0))
    d = ImageDraw.Draw(layer)
    steps = max(64, int(abs(end_deg - start_deg) * 2))
    r_half = thickness / 2.0
    for i in range(steps + 1):
        t = i / steps
        ang = math.radians(start_deg + (end_deg - start_deg) * t)
        x = cx + radius * math.cos(ang)
        y = cy + radius * math.sin(ang)
        d.ellipse((x - r_half, y - r_half, x + r_half, y + r_half), fill=color)
    if glow:
        img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(radius=thickness * 1.1)))
    img.alpha_composite(layer)


def draw_glyph_wallpaper(width: int, height: int, dark: bool, out_path: Path):
    bg = (10, 11, 14, 255) if dark else (232, 234, 238, 255)
    ring_faint = (56, 60, 70, 255) if dark else (178, 182, 192, 255)
    glyph_bright = (244, 246, 250, 250) if dark else (20, 22, 26, 240)
    glyph_mid = (128, 134, 146, 215) if dark else (98, 102, 114, 205)
    num_col = (132, 136, 146, 255) if dark else (88, 92, 102, 255)

    img = Image.new("RGBA", (width, height), bg)
    draw = ImageDraw.Draw(img)
    cx = width * 0.64
    cy = height * 0.50
    unit = min(width, height)

    draw_dot_arc(draw, cx, cy, unit * 0.34, 0, 355, 4.5, unit * 0.0026, ring_faint)
    draw_dot_arc(draw, cx, cy, unit * 0.23, 0, 354, 6.0, unit * 0.0022, ring_faint)
    stroke = unit * 0.013
    draw_thick_arc(img, cx, cy, unit * 0.28, stroke, -138, -22, glyph_bright, glow=dark)
    draw_thick_arc(img, cx, cy, unit * 0.28, stroke, 18, 142, glyph_mid, glow=False)
    draw_thick_arc(img, cx, cy, unit * 0.17, stroke * 0.9, -45, 210, glyph_bright, glow=dark)

    red_x = cx + unit * 0.14
    red_y = cy + unit * 0.37
    red_r = unit * 0.016
    red_layer = Image.new("RGBA", (width, height), RED + (0,))
    ImageDraw.Draw(red_layer).ellipse((red_x - red_r, red_y - red_r, red_x + red_r, red_y + red_r), fill=RED + (255,))
    if dark:
        img.alpha_composite(red_layer.filter(ImageFilter.GaussianBlur(radius=red_r * 1.2)))
    img.alpha_composite(red_layer)

    d = ImageDraw.Draw(img)
    d.text((int(width * 0.942), int(height * 0.916)), "03", font=load_doto(max(24, int(height * 0.028)), 750, 100), fill=num_col)
    final_img = add_subtle_grain(img, strength=3.5 if dark else 2.5, seed=303 if dark else 404)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(out_path, "PNG", optimize=True)


def draw_silk_wallpaper(width: int, height: int, dark: bool, out_path: Path):
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = xx / float(width)
    ny = yy / float(height)
    base = np.zeros((height, width, 3), dtype=np.float32)
    if dark:
        base[:, :, 0] = 10.0 + 26.0 * np.exp(-2.0 * ((nx - 0.72) ** 2 + (ny - 0.35) ** 2))
        base[:, :, 1] = 11.0 + 28.0 * np.exp(-2.0 * ((nx - 0.72) ** 2 + (ny - 0.35) ** 2))
        base[:, :, 2] = 15.0 + 38.0 * np.exp(-2.0 * ((nx - 0.72) ** 2 + (ny - 0.35) ** 2))
        w = np.exp(-2.4 * ((nx - 0.28) ** 2 + (ny - 0.70) ** 2))
        base[:, :, 0] += 66.0 * w
        base[:, :, 1] += 18.0 * w
        base[:, :, 2] += 24.0 * w
    else:
        base[:, :, 0] = 236.0 - 16.0 * ny
        base[:, :, 1] = 237.0 - 14.0 * ny
        base[:, :, 2] = 242.0 - 10.0 * ny
        w = np.exp(-2.2 * ((nx - 0.72) ** 2 + (ny - 0.35) ** 2))
        base[:, :, 0] += 14.0 * w
        base[:, :, 1] += 12.0 * w
        base[:, :, 2] += 10.0 * w
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    d = ImageDraw.Draw(img)
    num_col = (132, 136, 146, 210) if dark else (88, 92, 102, 210)
    d.text((int(width * 0.942), int(height * 0.916)), "04", font=load_doto(max(24, int(height * 0.028)), 750, 100), fill=num_col)
    final_img = add_subtle_grain(img, strength=2.6 if dark else 1.8, seed=601 if dark else 602)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(out_path, "PNG", optimize=True)


def draw_prism_wallpaper(width: int, height: int, dark: bool, out_path: Path):
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = xx / float(width)
    ny = yy / float(height)

    flute_phase = nx * 28.0
    flute_local = flute_phase - np.floor(flute_phase)
    refract = np.sin(flute_local * math.pi * 2.0) * 0.022
    rx = np.clip(nx + refract, 0.0, 1.0)
    ry = np.clip(ny + refract * 0.35, 0.0, 1.0)
    rib_spec = np.power(np.clip(1.0 - np.abs(flute_local - 0.18) * 5.2, 0.0, 1.0), 2.4)
    rib_shadow = np.power(np.clip(1.0 - np.abs(flute_local - 0.88) * 5.0, 0.0, 1.0), 2.0)

    base = np.zeros((height, width, 3), dtype=np.float32)
    if dark:
        base[:, :, 0] = 9.0 + 8.0 * (1.0 - ry)
        base[:, :, 1] = 10.0 + 10.0 * (1.0 - ry)
        base[:, :, 2] = 15.0 + 14.0 * (1.0 - ry)
        w1 = np.exp(-(((rx - 0.56) / 0.28) ** 2 + ((ry - 0.46) / 0.34) ** 2) * 1.45)
        w2 = np.exp(-(((rx - 0.28) / 0.26) ** 2 + ((ry - 0.62) / 0.32) ** 2) * 1.55)
        w3 = np.exp(-(((rx - 0.74) / 0.22) ** 2 + ((ry - 0.30) / 0.26) ** 2) * 1.70)
        base[:, :, 0] += 188.0 * w1 + 52.0 * w2 + 170.0 * w3
        base[:, :, 1] += 26.0 * w1 + 98.0 * w2 + 180.0 * w3
        base[:, :, 2] += 36.0 * w1 + 176.0 * w2 + 210.0 * w3
        base += rib_spec[:, :, None] * 26.0
        base -= rib_shadow[:, :, None] * 14.0
    else:
        base[:, :, 0] = 224.0 + 16.0 * (1.0 - ry)
        base[:, :, 1] = 228.0 + 14.0 * (1.0 - ry)
        base[:, :, 2] = 236.0 + 12.0 * (1.0 - ry)
        w1 = np.exp(-(((rx - 0.56) / 0.28) ** 2 + ((ry - 0.48) / 0.34) ** 2) * 1.45) * 0.42
        w2 = np.exp(-(((rx - 0.26) / 0.28) ** 2 + ((ry - 0.58) / 0.32) ** 2) * 1.50) * 0.36
        base[:, :, 0] = base[:, :, 0] * (1.0 - w1) + 225.0 * w1
        base[:, :, 1] = base[:, :, 1] * (1.0 - w1) + 52.0 * w1
        base[:, :, 2] = base[:, :, 2] * (1.0 - w1) + 60.0 * w1
        base[:, :, 0] = base[:, :, 0] * (1.0 - w2) + 142.0 * w2
        base[:, :, 1] = base[:, :, 1] * (1.0 - w2) + 174.0 * w2
        base[:, :, 2] = base[:, :, 2] * (1.0 - w2) + 224.0 * w2
        base += rib_spec[:, :, None] * 24.0
        base -= rib_shadow[:, :, None] * 12.0

    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    d = ImageDraw.Draw(img)
    num_col = (165, 170, 184, 215) if dark else (82, 86, 98, 215)
    d.text((int(width * 0.942), int(height * 0.916)), "05", font=load_doto(max(24, int(height * 0.028)), 750, 100), fill=num_col)
    final_img = add_subtle_grain(img, strength=2.6 if dark else 1.8, seed=701 if dark else 702)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(out_path, "PNG", optimize=True)


def draw_orbit_wallpaper(width: int, height: int, dark: bool, out_path: Path):
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = xx / float(width)
    ny = yy / float(height)
    base = np.zeros((height, width, 3), dtype=np.float32)
    cx_n, cy_n = 0.62, 0.50
    dist = np.sqrt(((nx - cx_n) * (width / float(height))) ** 2 + (ny - cy_n) ** 2)

    if dark:
        base[:, :, 0] = 8.0 + 18.0 * np.exp(-3.2 * dist ** 2)
        base[:, :, 1] = 9.0 + 20.0 * np.exp(-3.2 * dist ** 2)
        base[:, :, 2] = 13.0 + 28.0 * np.exp(-3.2 * dist ** 2)
        halo = np.exp(-((dist - 0.30) / 0.045) ** 2)
        base[:, :, 0] += 54.0 * halo
        base[:, :, 1] += 58.0 * halo
        base[:, :, 2] += 74.0 * halo
    else:
        base[:, :, 0] = 232.0 - 12.0 * dist
        base[:, :, 1] = 234.0 - 11.0 * dist
        base[:, :, 2] = 240.0 - 8.0 * dist
        halo = np.exp(-((dist - 0.30) / 0.045) ** 2) * 0.38
        base[:, :, 0] = base[:, :, 0] * (1.0 - halo) + 255.0 * halo
        base[:, :, 1] = base[:, :, 1] * (1.0 - halo) + 255.0 * halo
        base[:, :, 2] = base[:, :, 2] * (1.0 - halo) + 255.0 * halo

    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    draw = ImageDraw.Draw(img)
    cx, cy = width * cx_n, height * cy_n
    u = float(height)

    ring_col = (255, 255, 255, 58) if dark else (22, 26, 36, 56)
    ring_hi = (255, 255, 255, 165) if dark else (18, 22, 30, 150)
    for mult, w in ((0.44, 2), (0.35, 2), (0.25, 3), (0.15, 2)):
        r = u * mult
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=ring_col, width=w)
    draw_dot_arc(draw, cx, cy, u * 0.30, 0, 355, 3.0, u * 0.0022, ring_hi)
    draw_dot_arc(draw, cx, cy, u * 0.20, -60, 210, 5.0, u * 0.0028, ring_hi)
    draw_thick_arc(img, cx, cy, u * 0.35, u * 0.007, -110, 35, (242, 245, 252, 225) if dark else (20, 22, 28, 220), glow=dark)

    ang = math.radians(-38.0)
    rx = cx + u * 0.30 * math.cos(ang)
    ry = cy + u * 0.30 * math.sin(ang)
    rr = u * 0.022
    rl = Image.new("RGBA", (width, height), RED + (0,))
    ImageDraw.Draw(rl).ellipse((rx - rr, ry - rr, rx + rr, ry + rr), fill=RED + (255,))
    img.alpha_composite(rl.filter(ImageFilter.GaussianBlur(radius=rr * 1.4)))
    img.alpha_composite(rl)

    d = ImageDraw.Draw(img)
    num_col = (150, 155, 168, 215) if dark else (82, 86, 98, 215)
    d.text((int(width * 0.942), int(height * 0.916)), "06", font=load_doto(max(24, int(height * 0.028)), 750, 100), fill=num_col)
    final_img = add_subtle_grain(img, strength=3.0 if dark else 2.2, seed=801 if dark else 802)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(out_path, "PNG", optimize=True)


def draw_aurora_wallpaper(width: int, height: int, dark: bool, out_path: Path):
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = xx / float(width)
    ny = yy / float(height)
    base = np.zeros((height, width, 3), dtype=np.float32)

    wave_a = np.exp(-(((ny - 0.38 - 0.16 * np.sin(nx * 3.8 + 0.4)) / 0.14) ** 2))
    wave_b = np.exp(-(((ny - 0.64 + 0.15 * np.cos(nx * 3.2 - 0.6)) / 0.16) ** 2))
    core_a = np.exp(-(((ny - 0.38 - 0.16 * np.sin(nx * 3.8 + 0.4)) / 0.028) ** 2))

    if dark:
        base[:, :, 0] = 7.0 + 6.0 * ny
        base[:, :, 1] = 10.0 + 9.0 * ny
        base[:, :, 2] = 18.0 + 12.0 * (1.0 - ny)
        base[:, :, 0] += 36.0 * wave_a + 168.0 * wave_b + 120.0 * core_a
        base[:, :, 1] += 126.0 * wave_a + 26.0 * wave_b + 170.0 * core_a
        base[:, :, 2] += 215.0 * wave_a + 52.0 * wave_b + 230.0 * core_a
    else:
        base[:, :, 0] = 226.0 + 12.0 * (1.0 - ny)
        base[:, :, 1] = 232.0 + 10.0 * (1.0 - ny)
        base[:, :, 2] = 242.0 + 8.0 * (1.0 - ny)
        wa = wave_a * 0.40
        wb = wave_b * 0.34
        base[:, :, 0] = base[:, :, 0] * (1.0 - wa) + 92.0 * wa
        base[:, :, 1] = base[:, :, 1] * (1.0 - wa) + 166.0 * wa
        base[:, :, 2] = base[:, :, 2] * (1.0 - wa) + 236.0 * wa
        base[:, :, 0] = base[:, :, 0] * (1.0 - wb) + 226.0 * wb
        base[:, :, 1] = base[:, :, 1] * (1.0 - wb) + 74.0 * wb
        base[:, :, 2] = base[:, :, 2] * (1.0 - wb) + 92.0 * wb

    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    d = ImageDraw.Draw(img)
    num_col = (165, 174, 192, 215) if dark else (80, 86, 102, 215)
    d.text((int(width * 0.942), int(height * 0.916)), "07", font=load_doto(max(24, int(height * 0.028)), 750, 100), fill=num_col)
    final_img = add_subtle_grain(img, strength=2.8 if dark else 2.0, seed=901 if dark else 902)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(out_path, "PNG", optimize=True)


def draw_matrix_wallpaper(width: int, height: int, dark: bool, out_path: Path):
    bg = (9, 10, 13, 255) if dark else (232, 234, 238, 255)
    img = Image.new("RGBA", (width, height), bg)
    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    if dark:
        gd.ellipse((int(width * 0.32), int(height * 0.28), int(width * 0.88), int(height * 0.92)), fill=(120, 22, 32, 72))
        gd.ellipse((int(width * 0.08), int(height * 0.14), int(width * 0.56), int(height * 0.72)), fill=(48, 62, 92, 64))
    else:
        gd.ellipse((int(width * 0.32), int(height * 0.28), int(width * 0.88), int(height * 0.92)), fill=(220, 66, 74, 42))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(radius=width * 0.07)))

    dots_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots_layer)
    cols = 46
    rows = 24
    for r_i in range(rows):
        v = r_i / float(rows - 1)
        persp = 0.58 + 0.62 * (v ** 1.25)
        y_base = height * (0.20 + 0.74 * (v ** 1.18))
        for c_i in range(cols):
            u = (c_i / float(cols - 1)) - 0.5
            x = width * 0.5 + u * width * 0.96 * persp
            wave = math.sin(u * 7.2 + v * 4.6) * math.cos(v * 3.8 - u * 2.8)
            y = y_base - wave * height * 0.048 * persp
            intensity = max(0.0, min(1.0, 0.5 + 0.5 * wave))
            rad = max(1.8, (2.2 + 4.4 * intensity) * persp * (height / 1440.0))
            if wave > 0.72 and u > -0.05:
                col = (215, 25, 33, int(190 + 65 * intensity))
            elif dark:
                val = int(78 + 168 * intensity)
                col = (val, val + 3, min(255, val + 10), int(70 + 165 * intensity))
            else:
                val = int(146 - 116 * intensity)
                col = (val, val + 2, val + 8, int(65 + 165 * intensity))
            dd.ellipse((x - rad, y - rad, x + rad, y + rad), fill=col)

    img.alpha_composite(dots_layer)
    d = ImageDraw.Draw(img)
    num_col = (150, 155, 168, 215) if dark else (82, 86, 98, 215)
    d.text((int(width * 0.942), int(height * 0.916)), "08", font=load_doto(max(24, int(height * 0.028)), 750, 100), fill=num_col)
    final_img = add_subtle_grain(img, strength=3.0 if dark else 2.0, seed=1001 if dark else 1002)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(out_path, "PNG", optimize=True)


def draw_monochrome_wallpaper(width: int, height: int, dark: bool, out_path: Path):
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = xx / float(width)
    ny = yy / float(height)
    base = np.zeros((height, width, 3), dtype=np.float32)

    diag = nx * 0.72 + ny * 0.28
    sweep = np.exp(-(((diag - 0.56) / 0.14) ** 2))
    ridge = np.exp(-(((diag - 0.56) / 0.018) ** 2))
    halo = np.exp(-2.8 * (((nx - 0.22) ** 2) + ((ny - 0.72) ** 2)))

    if dark:
        val = 5.0 + 7.0 * (1.0 - ny) + 52.0 * sweep + 78.0 * ridge + 26.0 * halo
        base[:, :, 0] = val
        base[:, :, 1] = val + 1.0
        base[:, :, 2] = val + 3.0
    else:
        val = 236.0 + 10.0 * (1.0 - ny) - 58.0 * sweep - 42.0 * ridge - 18.0 * halo
        base[:, :, 0] = val
        base[:, :, 1] = val + 1.0
        base[:, :, 2] = val + 3.0

    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    d = ImageDraw.Draw(img)
    ring_col = (255, 255, 255, 72) if dark else (20, 22, 28, 64)
    cx, cy = width * 0.68, height * 0.50
    for mult in (0.36, 0.27, 0.18):
        r = height * mult
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=ring_col, width=2)
    draw_dot_arc(d, cx, cy, height * 0.225, -45, 220, 4.0, height * 0.0024, (240, 244, 250, 175) if dark else (20, 22, 28, 165))
    dot_r = height * 0.014
    d.ellipse((cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r), fill=RED + (255,))
    num_col = (150, 155, 168, 215) if dark else (82, 86, 98, 215)
    d.text((int(width * 0.942), int(height * 0.916)), "09", font=load_doto(max(24, int(height * 0.028)), 750, 100), fill=num_col)
    final_img = add_subtle_grain(img, strength=3.2 if dark else 2.2, seed=1101 if dark else 1102)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(out_path, "PNG", optimize=True)


def draw_dune_wallpaper(width: int, height: int, dark: bool, out_path: Path):
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = xx / float(width)
    ny = yy / float(height)
    base = np.zeros((height, width, 3), dtype=np.float32)

    crest1 = 0.56 + 0.11 * np.sin(nx * 3.1 - 0.4) + 0.04 * np.cos(nx * 6.5)
    crest2 = 0.72 + 0.08 * np.cos(nx * 2.6 + 0.7)
    shade1 = 1.0 / (1.0 + np.exp(-26.0 * (ny - crest1)))
    shade2 = 1.0 / (1.0 + np.exp(-22.0 * (ny - crest2)))
    rim1 = np.exp(-(((ny - crest1) / 0.024) ** 2))
    rim2 = np.exp(-(((ny - crest2) / 0.030) ** 2))
    sun = np.exp(-5.5 * (((nx - 0.72) * (width / float(height))) ** 2 + (ny - 0.30) ** 2))

    if dark:
        base[:, :, 0] = 14.0 + 36.0 * (1.0 - ny) + 125.0 * sun + 42.0 * shade1 - 24.0 * shade2 + 108.0 * rim1 + 64.0 * rim2
        base[:, :, 1] = 11.0 + 22.0 * (1.0 - ny) + 46.0 * sun + 24.0 * shade1 - 16.0 * shade2 + 54.0 * rim1 + 36.0 * rim2
        base[:, :, 2] = 13.0 + 18.0 * (1.0 - ny) + 28.0 * sun + 14.0 * shade1 - 10.0 * shade2 + 34.0 * rim1 + 22.0 * rim2
    else:
        base[:, :, 0] = 242.0 - 18.0 * shade1 - 22.0 * shade2 + 22.0 * rim1
        base[:, :, 1] = 234.0 - 28.0 * shade1 - 30.0 * shade2 + 16.0 * rim1
        base[:, :, 2] = 224.0 - 38.0 * shade1 - 36.0 * shade2 + 12.0 * rim1
        base[:, :, 0] = base[:, :, 0] * (1.0 - 0.25 * sun) + 228.0 * (0.25 * sun)
        base[:, :, 1] = base[:, :, 1] * (1.0 - 0.25 * sun) + 112.0 * (0.25 * sun)
        base[:, :, 2] = base[:, :, 2] * (1.0 - 0.25 * sun) + 84.0 * (0.25 * sun)

    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    d = ImageDraw.Draw(img)
    num_col = (182, 166, 156, 215) if dark else (96, 82, 74, 215)
    d.text((int(width * 0.942), int(height * 0.916)), "10", font=load_doto(max(24, int(height * 0.028)), 750, 100), fill=num_col)
    final_img = add_subtle_grain(img, strength=3.4 if dark else 2.4, seed=1201 if dark else 1202)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(out_path, "PNG", optimize=True)


def draw_grid_wallpaper(width: int, height: int, dark: bool, out_path: Path):
    bg = (9, 11, 15, 255) if dark else (234, 236, 241, 255)
    img = Image.new("RGBA", (width, height), bg)
    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    if dark:
        gd.ellipse((int(width * 0.16), int(height * 0.18), int(width * 0.84), int(height * 0.86)), fill=(32, 38, 52, 125))
        gd.ellipse((int(width * 0.56), int(height * 0.34), int(width * 0.86), int(height * 0.74)), fill=(165, 24, 34, 78))
    else:
        gd.ellipse((int(width * 0.56), int(height * 0.34), int(width * 0.86), int(height * 0.74)), fill=(215, 40, 48, 34))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(radius=width * 0.06)))

    grid_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(grid_layer)
    step = max(48, width // 36)
    line_col = (255, 255, 255, 18) if dark else (18, 22, 32, 18)
    cross_col = (255, 255, 255, 62) if dark else (18, 22, 32, 54)
    for x in range(step, width, step):
        d.line((x, 0, x, height), fill=line_col, width=1)
    for y in range(step, height, step):
        d.line((0, y, width, y), fill=line_col, width=1)
    for x in range(step * 2, width, step * 4):
        for y in range(step * 2, height, step * 4):
            d.line((x - 7, y, x + 7, y), fill=cross_col, width=2)
            d.line((x, y - 7, x, y + 7), fill=cross_col, width=2)

    bx1, by1 = int(width * 0.52), int(height * 0.28)
    bx2, by2 = int(width * 0.84), int(height * 0.72)
    frame_col = (255, 255, 255, 105) if dark else (20, 24, 34, 96)
    d.rounded_rectangle((bx1, by1, bx2, by2), radius=34, outline=frame_col, width=2)
    d.rounded_rectangle((bx1 + 26, by1 + 26, bx2 - 26, by2 - 26), radius=22, outline=(255, 255, 255, 42) if dark else (20, 24, 34, 38), width=2)
    d.ellipse((bx2 - 74, by1 + 44, bx2 - 46, by1 + 72), fill=RED + (255,))
    img.alpha_composite(grid_layer)

    dt = ImageDraw.Draw(img)
    num_col = (150, 155, 168, 215) if dark else (82, 86, 98, 215)
    dt.text((int(width * 0.942), int(height * 0.916)), "11", font=load_doto(max(24, int(height * 0.028)), 750, 100), fill=num_col)
    final_img = add_subtle_grain(img, strength=2.6 if dark else 1.8, seed=1301 if dark else 1302)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(out_path, "PNG", optimize=True)


def draw_cosmos_wallpaper(width: int, height: int, dark: bool, out_path: Path):
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = xx / float(width)
    ny = yy / float(height)
    base = np.zeros((height, width, 3), dtype=np.float32)

    neb1 = np.exp(-3.4 * (((nx - 0.34) / 0.44) ** 2 + ((ny - 0.44) / 0.38) ** 2))
    neb2 = np.exp(-4.0 * (((nx - 0.72) / 0.34) ** 2 + ((ny - 0.58) / 0.32) ** 2))
    arc = np.exp(-(((np.sqrt(((nx - 0.58) * (width / float(height))) ** 2 + (ny - 0.52) ** 2) - 0.34) / 0.032) ** 2))

    if dark:
        base[:, :, 0] = 6.0 + 48.0 * neb1 + 142.0 * neb2 + 78.0 * arc
        base[:, :, 1] = 7.0 + 26.0 * neb1 + 24.0 * neb2 + 86.0 * arc
        base[:, :, 2] = 14.0 + 118.0 * neb1 + 88.0 * neb2 + 132.0 * arc
    else:
        base[:, :, 0] = 228.0 - 24.0 * neb1 + 18.0 * neb2
        base[:, :, 1] = 230.0 - 30.0 * neb1 - 18.0 * neb2
        base[:, :, 2] = 242.0 - 6.0 * neb1 - 4.0 * neb2

    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    stars = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stars)
    rng = np.random.default_rng(1401 if dark else 1402)
    for _ in range(260):
        sx = float(rng.uniform(0, width))
        sy = float(rng.uniform(0, height))
        sr = float(rng.uniform(1.0, 2.8))
        al = int(rng.uniform(60, 220))
        col = (242, 246, 255, al) if dark else (30, 34, 52, al // 2)
        sd.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=col)
    img.alpha_composite(stars)

    d = ImageDraw.Draw(img)
    num_col = (165, 170, 190, 215) if dark else (80, 84, 102, 215)
    d.text((int(width * 0.942), int(height * 0.916)), "12", font=load_doto(max(24, int(height * 0.028)), 750, 100), fill=num_col)
    final_img = add_subtle_grain(img, strength=2.8 if dark else 2.0, seed=1403 if dark else 1404)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(out_path, "PNG", optimize=True)


def generate_svg_icon_pack():
    SVG_DIR.mkdir(parents=True, exist_ok=True)
    icons = {
        "browser": '<circle cx="12" cy="12" r="9"/><path d="M3.6 9h16.8M3.6 15h16.8"/><path d="M12 3a13.5 13.5 0 0 1 0 18M12 3a13.5 13.5 0 0 0 0 18"/>',
        "terminal": '<rect x="3" y="4" width="18" height="16" rx="4"/><path d="M7.5 10l3 2.5-3 2.5M12.5 15h4"/>',
        "files": '<path d="M3 7.5A2.5 2.5 0 0 1 5.5 5H9l2 2h7.5A2.5 2.5 0 0 1 21 9.5v8A2.5 2.5 0 0 1 18.5 20h-13A2.5 2.5 0 0 1 3 17.5z"/>',
        "apps": '<rect x="4" y="4" width="6.5" height="6.5" rx="2"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="2"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="2"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="2"/>',
        "settings": '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9c.26.6.85 1 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>',
        "sliders": '<path d="M4 7h16M4 17h16"/><circle cx="9" cy="7" r="2.2"/><circle cx="15" cy="17" r="2.2"/>',
        "theme": '<path d="M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8z"/>',
        "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.2M12 19.3v2.2M4.9 4.9l1.6 1.6M17.5 17.5l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.9 19.1l1.6-1.6M17.5 6.5l1.6-1.6"/>',
        "wifi": '<path d="M5 12.5a10 10 0 0 1 14 0M8.5 16a5.2 5.2 0 0 1 7 0M2 9a14.5 14.5 0 0 1 20 0"/><circle cx="12" cy="19.5" r="1.1" fill="currentColor" stroke="none"/>',
        "bluetooth": '<path d="M7 7.5l10 9-5 4.5V3l5 4.5-10 9"/>',
        "volume": '<path d="M11 5L6.5 9H3v6h3.5L11 19V5z"/><path d="M15.5 8.5a5 5 0 0 1 0 7M18.5 5.8a8.8 8.8 0 0 1 0 12.4"/>',
        "battery": '<rect x="2.5" y="7" width="16.5" height="10" rx="2.5"/><path d="M21 10.5v3"/><rect x="5" y="9.5" width="9.5" height="5" rx="1" fill="currentColor" stroke="none"/>',
        "bell": '<path d="M18 8.5a6 6 0 1 0-12 0c0 6-2.5 7.5-2.5 7.5h17S18 14.5 18 8.5z"/><path d="M10.3 20a2 2 0 0 0 3.4 0"/>',
        "lock": '<rect x="5" y="10.5" width="14" height="10" rx="3"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/>',
        "sleep": '<path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/>',
        "logout": '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="M16 17l5-5-5-5M21 12H9"/>',
        "restart": '<path d="M21 12a9 9 0 1 1-2.6-6.3"/><path d="M21 4v5h-5"/>',
        "power": '<path d="M12 3v9"/><path d="M18.4 6.6a9 9 0 1 1-12.8 0"/>',
        "play": '<polygon points="7,5 19,12 7,19" fill="currentColor" stroke="none"/>',
        "pause": '<rect x="6.5" y="5" width="3.5" height="14" rx="1.2" fill="currentColor" stroke="none"/><rect x="14" y="5" width="3.5" height="14" rx="1.2" fill="currentColor" stroke="none"/>',
        "next": '<polygon points="5,6 14,12 5,18" fill="currentColor" stroke="none"/><rect x="16" y="6" width="2.5" height="12" rx="1" fill="currentColor" stroke="none"/>',
        "layout": '<rect x="3" y="3" width="8" height="8" rx="2"/><rect x="13" y="3" width="8" height="12" rx="2"/><rect x="3" y="13" width="8" height="8" rx="2"/><rect x="13" y="17" width="8" height="4" rx="1.5"/>',
        "wallpaper": '<rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="8.5" cy="9.5" r="1.6"/><path d="M21 16l-5-5-6 6-3-3-4 4"/>',
        "laptop": '<rect x="4" y="5" width="16" height="11" rx="2"/><path d="M2 19h20"/>',
        "store": '<path d="M6 8h12l1.2 11a2 2 0 0 1-2 2H6.8a2 2 0 0 1-2-2L6 8z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/><circle cx="12" cy="14" r="1.5" fill="currentColor" stroke="none"/>',
        "phone": '<rect x="6" y="2.5" width="12" height="19" rx="2.8"/><circle cx="12" cy="11" r="2.8" stroke-dasharray="3 2"/><path d="M12 16.8v1.2"/>',
        "earbuds": '<path d="M7.5 11.5a3.5 3.5 0 1 1 3.5-3.5v10a1.5 1.5 0 0 1-3 0v-6.5z"/><path d="M16.5 11.5a3.5 3.5 0 1 0-3.5-3.5v10a1.5 1.5 0 0 0 3 0v-6.5z"/>',
        "watch": '<circle cx="12" cy="12" r="5.5"/><path d="M9.5 6.8V3.5h5v3.3M9.5 17.2v3.3h5v-3.3M12 9.5v2.8l2 1.2"/>',
        "ecosystem": '<circle cx="12" cy="12" r="2.6"/><circle cx="12" cy="12" r="7.8" stroke-dasharray="5 4"/><circle cx="18.5" cy="6.5" r="1.6" fill="currentColor" stroke="none"/><circle cx="5.5" cy="17.5" r="1.6" fill="currentColor" stroke="none"/>',
        "share": '<path d="M12 16V4M7.5 8.5L12 4l4.5 4.5"/><path d="M4 15v3.5A2.5 2.5 0 0 0 6.5 21h11a2.5 2.5 0 0 0 2.5-2.5V15"/>',
        "search": '<circle cx="11" cy="11" r="6.8"/><path d="M20 20l-4.2-4.2"/>',
        "windows": '<rect x="3.5" y="3.5" width="7.5" height="7.5" rx="1.5"/><rect x="13" y="3.5" width="7.5" height="7.5" rx="1.5"/><rect x="3.5" y="13" width="7.5" height="7.5" rx="1.5"/><rect x="13" y="13" width="7.5" height="7.5" rx="1.5"/>',
        "vpn": '<path d="M12 2.5l7.5 3.2v5.8c0 5-3.2 8.7-7.5 10-4.3-1.3-7.5-5-7.5-10V5.7L12 2.5z"/><circle cx="12" cy="11.5" r="2.2"/><path d="M12 13.7v2.6"/>',
        "ai": '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9L12 3z"/><circle cx="18.5" cy="17.5" r="1.4" fill="currentColor" stroke="none"/><circle cx="5.5" cy="17.5" r="1.1" fill="currentColor" stroke="none"/>',
        "vm": '<rect x="3" y="4" width="18" height="12" rx="2.5"/><path d="M8 20h8M12 16v4"/><rect x="7" y="7.5" width="10" height="5" rx="1" stroke-dasharray="2.5 2"/>',
        "plus": '<path d="M12 5v14M5 12h14"/>',
        "upload": '<path d="M12 16V4M7 9l5-5 5 5"/><path d="M4 17v1.5A2.5 2.5 0 0 0 6.5 21h11a2.5 2.5 0 0 0 2.5-2.5V17"/>',
        "weather": '<path d="M17.5 19H7a4.5 4.5 0 0 1-.5-8.97A5.5 5.5 0 0 1 17.3 9.2 3.8 3.8 0 0 1 17.5 19z"/>',
        "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3.2 2"/>',
        "timer": '<circle cx="12" cy="13" r="7.5"/><path d="M9.5 3h5M12 13l2.6-2.6"/>',
        "motion": '<path d="M4 17c2.8-8 5.2-10 8-10s5.2 2 8 10"/><circle cx="12" cy="7" r="2.2"/><path d="M3 17h18"/>',
        "screenshot": '<path d="M4 8V6a2 2 0 0 1 2-2h2M16 4h2a2 2 0 0 1 2 2v2M20 16v2a2 2 0 0 1-2 2h-2M8 20H6a2 2 0 0 1-2-2v-2"/><circle cx="12" cy="12" r="3"/>',
        "clipboard": '<rect x="5" y="4" width="14" height="17" rx="2.5"/><path d="M9 4V3h6v1M9 10h6M9 14h4"/>',
    }
    for name, body in icons.items():
        for variant, stroke in (("light", "#ffffff"), ("dark", "#0e0f12"), ("red", "#d71921")):
            svg = (
                f'<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" '
                f'fill="none" stroke="{stroke}" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" '
                f'style="color:{stroke}">{body}</svg>\n'
            )
            (SVG_DIR / f"{name}-{variant}.svg").write_text(svg, encoding="utf-8")


def generate_plymouth_assets():
    PLYMOUTH_DIR.mkdir(parents=True, exist_ok=True)
    logo = Image.new("RGBA", (760, 190), (0, 0, 0, 0))
    d = ImageDraw.Draw(logo)
    title_font = load_doto(68, weight=900, roundness=100)
    sub_font = load_doto(22, weight=800, roundness=100)
    text = "NOTHINGARCH"
    bbox = d.textbbox((0, 0), text, font=title_font)
    tw = bbox[2] - bbox[0]
    tx = (760 - tw) // 2
    d.text((tx, 24), text, font=title_font, fill=(255, 255, 255, 255))
    d.ellipse((tx + tw + 16, 74, tx + tw + 32, 90), fill=RED + (255,))
    sub = "LINUX // GLASS EDITION"
    sbbox = d.textbbox((0, 0), sub, font=sub_font)
    sw = sbbox[2] - sbbox[0]
    d.text(((760 - sw) // 2, 124), sub, font=sub_font, fill=(210, 214, 224, 255))
    logo.save(PLYMOUTH_DIR / "logo.png", "PNG")

    frame_count = 24
    size = 112
    cx = cy = size / 2.0
    radius = 38.0
    dots = 12
    for idx in range(frame_count):
        frame = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        fd = ImageDraw.Draw(frame)
        head = (idx / frame_count) * dots
        for k in range(dots):
            ang = math.radians((k / dots) * 360.0 - 90.0)
            x = cx + radius * math.cos(ang)
            y = cy + radius * math.sin(ang)
            delta = (head - k) % dots
            if delta < 1.1:
                color = RED + (255,)
                r = 6.2
            elif delta < 4.5:
                alpha = int(255 * (1.0 - (delta / 5.0)))
                color = (245, 245, 247, max(65, alpha))
                r = 4.8
            else:
                color = (56, 58, 66, 175)
                r = 3.5
            fd.ellipse((x - r, y - r, x + r, y + r), fill=color)
        frame.save(PLYMOUTH_DIR / f"throbber-{idx:02d}.png", "PNG")

    lock = Image.new("RGBA", (72, 72), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lock)
    ld.arc((20, 10, 52, 42), 180, 360, fill=(245, 245, 247, 255), width=5)
    ld.rounded_rectangle((14, 30, 58, 62), radius=10, outline=(245, 245, 247, 255), width=4, fill=(17, 18, 20, 240))
    ld.ellipse((31, 41, 41, 51), fill=RED + (255,))
    lock.save(PLYMOUTH_DIR / "lock.png", "PNG")

    entry = Image.new("RGBA", (380, 48), (0, 0, 0, 0))
    ImageDraw.Draw(entry).rounded_rectangle((1, 1, 378, 46), radius=23, fill=(17, 18, 20, 245), outline=(66, 68, 76, 255), width=2)
    entry.save(PLYMOUTH_DIR / "entry.png", "PNG")

    bullet = Image.new("RGBA", (14, 14), (0, 0, 0, 0))
    ImageDraw.Draw(bullet).ellipse((2, 2, 12, 12), fill=RED + (255,))
    bullet.save(PLYMOUTH_DIR / "bullet.png", "PNG")


def generate_grub_assets():
    for target in (GRUB_SYS_DIR, GRUB_ISO_DIR):
        target.mkdir(parents=True, exist_ok=True)
    w, h = 1920, 1080
    bg = Image.new("RGBA", (w, h), (10, 11, 13, 255))
    d = ImageDraw.Draw(bg)
    rc_cx, rc_cy, rc_r = 1480, 540, 220
    d.pieslice((rc_cx - rc_r, rc_cy - rc_r, rc_cx + rc_r, rc_cy + rc_r), 90, 270, fill=(188, 22, 30, 255))
    d.rounded_rectangle((1490, 310, 1840, 770), radius=140, fill=(46, 48, 54, 255))
    d.rounded_rectangle((1140, 330, 1340, 750), radius=34, fill=(32, 34, 38, 255))

    head_font = load_doto(60, weight=900, roundness=100)
    sub_font = load_doto(24, weight=850, roundness=100)
    d.text((120, 106), "NOTHINGARCH", font=head_font, fill=(255, 255, 255, 255))
    hbbox = d.textbbox((120, 106), "NOTHINGARCH", font=head_font)
    dot_x, dot_y = hbbox[2] + 18, hbbox[3] - 14
    d.ellipse((dot_x, dot_y, dot_x + 14, dot_y + 14), fill=RED + (255,))
    d.text((122, 184), "BOOT MANAGER // UEFI & BIOS", font=sub_font, fill=(214, 218, 226, 255))
    d.rounded_rectangle((112, 248, 1020, 860), radius=26, fill=(16, 17, 20, 245), outline=(60, 64, 74, 255), width=2)
    d.text((122, 920), "ARROWS: SELECT    ENTER: BOOT    E: EDIT    C: CONSOLE", font=load_doto(22, weight=800, roundness=100), fill=(212, 216, 226, 255))
    bg_final = add_subtle_grain(bg, strength=4.0, seed=77)

    sel_c = Image.new("RGBA", (32, 52), (30, 32, 36, 255))
    sc_d = ImageDraw.Draw(sel_c)
    sc_d.line((0, 0, 32, 0), fill=(76, 80, 90, 255), width=1)
    sc_d.line((0, 51, 32, 51), fill=(76, 80, 90, 255), width=1)
    sel_w = Image.new("RGBA", (24, 52), (0, 0, 0, 0))
    sw_d = ImageDraw.Draw(sel_w)
    sw_d.rounded_rectangle((0, 0, 46, 51), radius=24, fill=(30, 32, 36, 255), outline=(76, 80, 90, 255), width=1)
    sw_d.ellipse((9, 20, 21, 32), fill=RED + (255,))
    sel_e = Image.new("RGBA", (24, 52), (0, 0, 0, 0))
    ImageDraw.Draw(sel_e).rounded_rectangle((-24, 0, 23, 51), radius=24, fill=(30, 32, 36, 255), outline=(76, 80, 90, 255), width=1)

    for target in (GRUB_SYS_DIR, GRUB_ISO_DIR):
        bg_final.save(target / "background.png", "PNG", optimize=True)
        sel_c.save(target / "select_c.png", "PNG")
        sel_w.save(target / "select_w.png", "PNG")
        sel_e.save(target / "select_e.png", "PNG")


def generate_sddm_and_cover():
    SDDM_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    ICON_DIR.mkdir(parents=True, exist_ok=True)

    s = 512
    avatar = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ad = ImageDraw.Draw(avatar)
    ad.ellipse((8, 8, s - 8, s - 8), fill=(22, 24, 28, 255), outline=(88, 92, 104, 255), width=6)
    draw_dot_arc(ad, s / 2, s / 2, 204, 0, 350, 12, 5.5, (140, 146, 160, 255))
    ad.ellipse((190, 138, 322, 270), fill=(246, 248, 252, 255))
    ad.pieslice((126, 286, 386, 496), 180, 360, fill=(246, 248, 252, 255))
    ad.ellipse((392, 84, 434, 126), fill=RED + (255,))
    avatar.resize((256, 256), Image.Resampling.LANCZOS).save(SDDM_ASSETS_DIR / "avatar.png", "PNG")

    yy, xx = np.mgrid[0:512, 0:512].astype(np.float32)
    nx, ny = xx / 512.0, yy / 512.0
    cov = np.zeros((512, 512, 3), dtype=np.float32)
    cov[:, :, 0] = 20.0 + 36.0 * np.exp(-3.5 * ((nx - 0.35) ** 2 + (ny - 0.30) ** 2)) + 135.0 * np.exp(-5.0 * ((nx - 0.70) ** 2 + (ny - 0.68) ** 2))
    cov[:, :, 1] = 22.0 + 44.0 * np.exp(-3.5 * ((nx - 0.35) ** 2 + (ny - 0.30) ** 2)) + 24.0 * np.exp(-5.0 * ((nx - 0.70) ** 2 + (ny - 0.68) ** 2))
    cov[:, :, 2] = 28.0 + 62.0 * np.exp(-3.5 * ((nx - 0.35) ** 2 + (ny - 0.30) ** 2)) + 32.0 * np.exp(-5.0 * ((nx - 0.70) ** 2 + (ny - 0.68) ** 2))
    cimg = Image.fromarray(np.clip(cov, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    cd = ImageDraw.Draw(cimg)
    cd.ellipse((86, 86, 426, 426), outline=(255, 255, 255, 95), width=4)
    cd.ellipse((150, 150, 362, 362), outline=(255, 255, 255, 70), width=3)
    draw_dot_arc(cd, 256, 256, 134, 0, 345, 15, 3.8, (255, 255, 255, 195))
    cd.ellipse((238, 238, 274, 274), fill=RED + (255,))
    cimg.convert("RGB").resize((256, 256), Image.Resampling.LANCZOS).save(ICON_DIR / "album-placeholder.png", "PNG", optimize=True)

    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#1b1d22"/>
      <stop offset="100%" stop-color="#07080a"/>
    </linearGradient>
  </defs>
  <rect width="128" height="128" rx="32" fill="url(#g)" stroke="#ffffff" stroke-opacity="0.18" stroke-width="2"/>
  <circle cx="64" cy="64" r="40" fill="none" stroke="#FFFFFF" stroke-width="5.5" stroke-dasharray="9 9" stroke-linecap="round"/>
  <circle cx="64" cy="64" r="21" fill="none" stroke="#A6AAB6" stroke-width="4.5" stroke-dasharray="6 8" stroke-linecap="round"/>
  <circle cx="95" cy="93" r="9" fill="#D71921"/>
</svg>
"""
    (ICON_DIR / "nothingarch-logo.svg").write_text(svg, encoding="utf-8")


def write_wav_stereo_48k(path: Path, samples: list, sample_rate: int = 48000):
    path.parent.mkdir(parents=True, exist_ok=True)
    tail_zeros = [0.0] * int(sample_rate * 0.16)
    padded = list(samples) + tail_zeros
    fade_n = min(480, len(samples))
    for i in range(fade_n):
        idx = len(samples) - fade_n + i
        padded[idx] *= 1.0 - (i / fade_n)
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for s in padded:
            clamped = max(-1.0, min(1.0, s))
            iv = int(clamped * 32767)
            frames.extend(struct.pack("<hh", iv, iv))
        wf.writeframes(bytes(frames))


def synth_tone(freq: float, dur: float, amp: float = 0.22, attack: float = 0.005, decay: float = 14.0, sr: int = 48000) -> list:
    n = int(sr * dur)
    out = []
    for i in range(n):
        t = i / sr
        env = min(1.0, t / max(attack, 1e-5)) * math.exp(-decay * t)
        val = math.sin(2.0 * math.pi * freq * t) + 0.16 * math.sin(2.0 * math.pi * freq * 2.0 * t)
        out.append(amp * env * val)
    return out


def mix_sequence(events: list, total_dur: float, sr: int = 48000) -> list:
    buf = [0.0] * int(sr * total_dur)
    for start, tone in events:
        offset = int(start * sr)
        for i, val in enumerate(tone):
            idx = offset + i
            if idx < len(buf):
                buf[idx] += val
    return buf


def generate_sounds():
    SOUNDS_DIR.mkdir(parents=True, exist_ok=True)
    write_wav_stereo_48k(SOUNDS_DIR / "desktop-login.wav", mix_sequence([(0.0, synth_tone(523.25, 0.18, 0.18)), (0.09, synth_tone(659.25, 0.18, 0.18)), (0.18, synth_tone(783.99, 0.24, 0.20))], 0.48))
    write_wav_stereo_48k(SOUNDS_DIR / "message-new-instant.wav", mix_sequence([(0.0, synth_tone(987.77, 0.10, 0.18, decay=24.0)), (0.07, synth_tone(1318.51, 0.18, 0.18, decay=18.0))], 0.28))
    write_wav_stereo_48k(SOUNDS_DIR / "theme-switch.wav", mix_sequence([(0.0, synth_tone(1280.0, 0.04, 0.16, decay=60.0))], 0.08))
    write_wav_stereo_48k(SOUNDS_DIR / "screen-capture.wav", mix_sequence([(0.0, synth_tone(1600.0, 0.03, 0.20, decay=70.0)), (0.04, synth_tone(1100.0, 0.04, 0.16, decay=55.0))], 0.10))
    write_wav_stereo_48k(SOUNDS_DIR / "audio-volume-change.wav", mix_sequence([(0.0, synth_tone(960.0, 0.035, 0.14, decay=65.0))], 0.06))
    write_wav_stereo_48k(SOUNDS_DIR / "bell.wav", mix_sequence([(0.0, synth_tone(1046.5, 0.14, 0.16, decay=20.0))], 0.18))
    write_wav_stereo_48k(SOUNDS_DIR / "power-plug.wav", mix_sequence([(0.0, synth_tone(523.25, 0.12, 0.16, decay=20.0)), (0.08, synth_tone(783.99, 0.18, 0.18, decay=14.0))], 0.30))
    write_wav_stereo_48k(SOUNDS_DIR / "device-added.wav", mix_sequence([(0.0, synth_tone(587.33, 0.12, 0.16, decay=22.0)), (0.08, synth_tone(880.00, 0.16, 0.16, decay=18.0))], 0.26))
    write_wav_stereo_48k(SOUNDS_DIR / "device-removed.wav", mix_sequence([(0.0, synth_tone(880.00, 0.12, 0.16, decay=22.0)), (0.08, synth_tone(587.33, 0.16, 0.16, decay=18.0))], 0.26))


def sync_preview_assets():
    PREVIEW_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for name in (
        "nothing-dark-liquid.png", "nothing-light-liquid.png",
        "nothing-dark-shapes.png", "nothing-light-shapes.png",
        "nothing-dark-glyph.png", "nothing-light-glyph.png",
        "nothing-dark-silk.png", "nothing-light-silk.png",
        "nothing-dark-prism.png", "nothing-light-prism.png",
        "nothing-dark-orbit.png", "nothing-light-orbit.png",
        "nothing-dark-aurora.png", "nothing-light-aurora.png",
        "nothing-dark-matrix.png", "nothing-light-matrix.png",
        "nothing-dark-monochrome.png", "nothing-light-monochrome.png",
        "nothing-dark-dune.png", "nothing-light-dune.png",
        "nothing-dark-grid.png", "nothing-light-grid.png",
        "nothing-dark-cosmos.png", "nothing-light-cosmos.png",
    ):
        src = BG_DIR / name
        if src.exists():
            im = Image.open(src)
            im.thumbnail((1920, 1080), Image.Resampling.LANCZOS)
            im.save(PREVIEW_ASSETS_DIR / name, "PNG", optimize=True)
    for asset in (FONT_PATH, SDDM_ASSETS_DIR / "avatar.png", ICON_DIR / "album-placeholder.png"):
        if asset.exists():
            shutil.copy2(asset, PREVIEW_ASSETS_DIR / asset.name)
    prev_svg = PREVIEW_ASSETS_DIR / "svg"
    if prev_svg.exists():
        shutil.rmtree(prev_svg)
    shutil.copytree(SVG_DIR, prev_svg)


def main():
    draw_liquid_glass_wallpaper(2560, 1440, dark=True, out_path=BG_DIR / "nothing-dark-liquid.png")
    draw_liquid_glass_wallpaper(2560, 1440, dark=False, out_path=BG_DIR / "nothing-light-liquid.png")
    draw_shapes_wallpaper(2560, 1440, dark=True, out_path=BG_DIR / "nothing-dark-shapes.png")
    draw_shapes_wallpaper(2560, 1440, dark=False, out_path=BG_DIR / "nothing-light-shapes.png")
    draw_glyph_wallpaper(2560, 1440, dark=True, out_path=BG_DIR / "nothing-dark-glyph.png")
    draw_glyph_wallpaper(2560, 1440, dark=False, out_path=BG_DIR / "nothing-light-glyph.png")
    draw_silk_wallpaper(2560, 1440, dark=True, out_path=BG_DIR / "nothing-dark-silk.png")
    draw_silk_wallpaper(2560, 1440, dark=False, out_path=BG_DIR / "nothing-light-silk.png")
    draw_prism_wallpaper(2560, 1440, dark=True, out_path=BG_DIR / "nothing-dark-prism.png")
    draw_prism_wallpaper(2560, 1440, dark=False, out_path=BG_DIR / "nothing-light-prism.png")
    draw_orbit_wallpaper(2560, 1440, dark=True, out_path=BG_DIR / "nothing-dark-orbit.png")
    draw_orbit_wallpaper(2560, 1440, dark=False, out_path=BG_DIR / "nothing-light-orbit.png")
    draw_aurora_wallpaper(2560, 1440, dark=True, out_path=BG_DIR / "nothing-dark-aurora.png")
    draw_aurora_wallpaper(2560, 1440, dark=False, out_path=BG_DIR / "nothing-light-aurora.png")
    draw_matrix_wallpaper(2560, 1440, dark=True, out_path=BG_DIR / "nothing-dark-matrix.png")
    draw_matrix_wallpaper(2560, 1440, dark=False, out_path=BG_DIR / "nothing-light-matrix.png")
    draw_monochrome_wallpaper(2560, 1440, dark=True, out_path=BG_DIR / "nothing-dark-monochrome.png")
    draw_monochrome_wallpaper(2560, 1440, dark=False, out_path=BG_DIR / "nothing-light-monochrome.png")
    draw_dune_wallpaper(2560, 1440, dark=True, out_path=BG_DIR / "nothing-dark-dune.png")
    draw_dune_wallpaper(2560, 1440, dark=False, out_path=BG_DIR / "nothing-light-dune.png")
    draw_grid_wallpaper(2560, 1440, dark=True, out_path=BG_DIR / "nothing-dark-grid.png")
    draw_grid_wallpaper(2560, 1440, dark=False, out_path=BG_DIR / "nothing-light-grid.png")
    draw_cosmos_wallpaper(2560, 1440, dark=True, out_path=BG_DIR / "nothing-dark-cosmos.png")
    draw_cosmos_wallpaper(2560, 1440, dark=False, out_path=BG_DIR / "nothing-light-cosmos.png")
    generate_svg_icon_pack()
    generate_plymouth_assets()
    generate_grub_assets()
    generate_sddm_and_cover()
    generate_sounds()
    sync_preview_assets()
    print("GLASS_ASSETS_AND_SVGS_OK")


if __name__ == "__main__":
    main()
