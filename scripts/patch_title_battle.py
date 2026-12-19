#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Composite ЛИЦАР ЛОПАТИ + СУТИЧКА into titleScreenBattle.anb (frame_3 / Western) using pure-Python WFLZ."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from PIL import Image

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import wflz  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC_ANB = ROOT / "work/unpacked/global/menus/titleScreenBattle.anb"
LOGO_TOP = ROOT / "work/preview/hud_all/titleScreen/1313162854/frame_0.png"
SUTYCHKA_SRC = Path(
    r"C:\Users\nyaks\.gemini\antigravity-cli\brain\3778c7fa-1c65-4042-b219-e1f37bb4ff51\sutychka_logo_pixelart_1797708950484.jpg"
)
OUT_ANB = ROOT / "work/patched_anbs/global/menus/titleScreenBattle.anb"
PREVIEW = ROOT / "work/preview/extra_patched/titleScreenBattle_f3_preview.png"

# Exact palette extracted from original titleScreenBattle.anb frame_3
SHOWDOWN_PALETTE = [
    (0, 0, 0),
    (140, 24, 0),
    (146, 18, 0),
    (172, 16, 0),
    (228, 96, 24),
    (229, 90, 18),
    (247, 178, 0),
    (250, 54, 0),
    (250, 182, 0),
    (250, 214, 130),
    (252, 56, 0),
    (252, 160, 72),
    (252, 216, 132),
    (252, 224, 180),
    (252, 252, 252),
    (255, 255, 255),
]


def is_magenta(r: int, g: int, b: int) -> bool:
    if r > 145 and b > 145 and g < 120 and (r - g) > 60 and (b - g) > 60:
        return True
    return math.sqrt((r - 255) ** 2 + g * g + (b - 255) ** 2) < 140


def nearest_color(r: int, g: int, b: int) -> tuple[int, int, int]:
    best = SHOWDOWN_PALETTE[0]
    best_d = 10**12
    for pr, pg, pb in SHOWDOWN_PALETTE:
        dr, dg, db = r - pr, g - pg, b - pb
        d = 3 * dr * dr + 4 * dg * dg + 2 * db * db
        if d < best_d:
            best_d = d
            best = (pr, pg, pb)
    return best


def extract_sutychka(max_w: int = 286, max_h: int = 86) -> Image.Image:
    raw = Image.open(SUTYCHKA_SRC).convert("RGB")
    w, h = raw.size
    px = raw.load()

    mask = [[False] * w for _ in range(h)]
    min_x, min_y, max_x, max_y = w, h, -1, -1
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if not is_magenta(r, g, b):
                mask[y][x] = True
                if x < min_x: min_x = x
                if x > max_x: max_x = x
                if y < min_y: min_y = y
                if y > max_y: max_y = y

    crop = Image.new("RGBA", (max_x - min_x + 1, max_y - min_y + 1), (0, 0, 0, 0))
    cpx = crop.load()
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            if not mask[y][x]:
                continue
            r, g, b = px[x, y]
            # Strip thin magenta JPEG fringe
            if b > r + 25 and b > g + 35:
                continue
            if r > 90 and b > 90 and g < 55 and (b - g) > 50:
                continue
            # Dark purple-ish fringe around outer orange/black outline -> pure black
            if b > r + 15 and max(r, g, b) < 90:
                cpx[x - min_x, y - min_y] = (0, 0, 0, 255)
            else:
                cpx[x - min_x, y - min_y] = (r, g, b, 255)

    crop = crop.crop(crop.getbbox())
    cw, ch = crop.size
    scale = min(max_w / cw, max_h / ch)
    nw, nh = max(1, round(cw * scale)), max(1, round(ch * scale))
    small = crop.resize((nw, nh), Image.BOX)

    out = Image.new("RGBA", (nw, nh), (0, 0, 0, 0))
    sp = small.load()
    op = out.load()
    for y in range(nh):
        for x in range(nw):
            r, g, b, a = sp[x, y]
            if a < 140:
                continue
            # Suppress lingering magenta fringe after downsampling
            if b > g + 55 and b > r - 20 and g < 120:
                continue
            pr, pg, pb = nearest_color(r, g, b)
            op[x, y] = (pr, pg, pb, 255)

    return out.crop(out.getbbox())


def main() -> None:
    PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    logo_top = Image.open(LOGO_TOP).convert("RGBA")  # 268x100
    # Crop tight around non-transparent pixels & scale nicely for top of Showdown lockup
    logo_tight = logo_top.crop(logo_top.getbbox())
    top_w = 198
    top_h = round(logo_tight.height * (top_w / logo_tight.width))
    top_scaled = logo_tight.resize((top_w, top_h), Image.BOX)
    # Re-quantize top_scaled strictly to opaque Showdown palette
    t_clean = Image.new("RGBA", top_scaled.size, (0, 0, 0, 0))
    tsp, tcp = top_scaled.load(), t_clean.load()
    for y in range(top_scaled.height):
        for x in range(top_scaled.width):
            r, g, b, a = tsp[x, y]
            if a >= 140:
                pr, pg, pb = nearest_color(r, g, b)
                tcp[x, y] = (pr, pg, pb, 255)

    sub = extract_sutychka(max_w=286, max_h=72)
    print(f"top={t_clean.size}, sutychka={sub.size}")

    canvas_w, canvas_h = 288, 152  # multiples of 4, matching original 289x151
    canvas = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))

    top_x = (canvas_w - t_clean.width) // 2
    top_y = 1
    sub_x = (canvas_w - sub.width) // 2
    sub_y = canvas_h - 1 - sub.height

    canvas.alpha_composite(t_clean, (top_x, top_y))
    canvas.alpha_composite(sub, (sub_x, sub_y))

    # Patch titleScreenBattle.anb frame_3 (Western / English / German slot)
    m = wflz.load_anb(SRC_ANB)
    frs = wflz.get_nodes(10, m["Node"], [])
    f3 = frs[3]
    wflz.set_frame_image(f3, canvas, pos_origin=(-142.0, -118.0), update_bounds=True)
    wflz.save_anb(m, OUT_ANB)
    print(f"Saved patched {OUT_ANB} ({OUT_ANB.stat().st_size} B)")

    # Preview on Showdown night-blue sky background (original vs Ukrainian)
    orig_f3 = wflz.reassemble_frame(wflz.get_nodes(10, wflz.load_anb(SRC_ANB)["Node"], [])[3])
    pad = 12
    sheet = Image.new("RGBA", ((canvas_w + pad * 2) * 2, canvas_h + pad * 2), (24, 24, 96, 255))
    sheet.alpha_composite(orig_f3, (pad, pad))
    sheet.alpha_composite(canvas, (canvas_w + pad * 3, pad))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(PREVIEW)
    print(f"Saved preview -> {PREVIEW}")


if __name__ == "__main__":
    main()
