#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Remaster Ukrainian titleScreen.anb and titleScreenBattle.anb logos for crisp pixel-art fidelity.

Improvements over the initial pass:
1. Main logo (ЛИЦАР ЛОПАТИ):
   - Cleans isolated 1px outline spikes/noise (e.g. left tail of Л).
   - Restores crisp pure-white (252,248,252) specular highlights along top bevels
     and vivid red-orange (172,16,0) inner shadow bevels to match original f0 balance.
   - Adds uniform 1px black outline + subtle 1px bottom-right shadow pass.
2. СКАРБНИЦЯ (f13):
   - Hand-crafted 10px-tall pixel serif glyphs matching TREASURE TROVE's exact
     10-row metallic gradient, stroke weight, and 1px black outline.
3. Campaign subtitles (f4, f7, f9, f11):
   - Preserves crisp remastered main logo (re-sharpened outline + top specular after scaling).
   - Restores authentic campaign shadow/outline colors (purple (34,18,59) for Plague,
     deep crimson (54,9,0) for Specter, crisp black drop shadow for Hope & King).
4. Battle Showdown (titleScreenBattle.anb frame_3):
   - Adds the iconic fiery yellow/orange outer outline around ЛИЦАР ЛОПАТИ
     to unify it with СУТИЧКА just like the original SHOVEL KNIGHT SHOWDOWN lockup.

Outputs comparison previews to work/preview/remastered/ without overwriting backups.
Pass --apply to also write the remastered frames back into work/preview/hud_all/titleScreen/
and work/patched_anbs/global/menus/titleScreenBattle.anb.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import wflz  # noqa: E402

TS_DIR = ROOT / "work/preview/hud_all/titleScreen"
PREVIEW_OLD = ROOT / "work/preview/hud_all"
OUT_DIR = ROOT / "work/preview/remastered"
ORIG_BATTLE_ANB = ROOT / "work/unpacked/global/menus/titleScreenBattle.anb"
LOC_BATTLE_ANB = ROOT / "work/patched_anbs/global/menus/titleScreenBattle.anb"

# Exact Shovel Knight 7-color logo palette
BLACK = (0, 0, 0)
MAROON = (140, 24, 0)
RED = (172, 16, 0)
ORANGE = (228, 96, 24)
LIGHT_ORANGE = (252, 160, 72)
CREAM = (252, 224, 180)
WHITE = (252, 248, 252)

GOLD_PALETTE = [BLACK, MAROON, RED, ORANGE, LIGHT_ORANGE, CREAM, WHITE]

# Exact 10-row vertical gradient sampled from original TREASURE TROVE bar
TROVE_GRADIENT_10 = [
    WHITE,         # row 0
    WHITE,         # row 1
    CREAM,         # row 2
    CREAM,         # row 3
    LIGHT_ORANGE,  # row 4
    ORANGE,        # row 5
    ORANGE,        # row 6
    RED,           # row 7
    RED,           # row 8
    MAROON,        # row 9
]

# Crisp 10px-tall pixel serif font for СКАРБНИЦЯ (matching TREASURE TROVE style)
# Each row uses '#' for letter fill and '.' for transparent.
TROVE_GLYPHS_10: dict[str, list[str]] = {
    "С": [
        "..#####..",
        ".##...##.",
        "##.....##",
        "##.......",
        "##.......",
        "##.......",
        "##.......",
        "##.....##",
        ".##...##.",
        "..#####..",
    ],
    "К": [
        "###...###",
        ".##..##..",
        ".##.##...",
        ".####....",
        ".####....",
        ".##.##...",
        ".##..##..",
        ".##...##.",
        ".##...##.",
        "###...###",
    ],
    "А": [
        "...###...",
        "..##.##..",
        "..##.##..",
        ".##...##.",
        ".##...##.",
        ".#######.",
        "##.....##",
        "##.....##",
        "##.....##",
        "###...###",
    ],
    "Р": [
        "######...",
        ".##..##..",
        ".##...##.",
        ".##...##.",
        ".##..##..",
        ".#####...",
        ".##......",
        ".##......",
        ".##......",
        "###......",
    ],
    "Б": [
        "########.",
        ".##...##.",
        ".##......",
        ".##......",
        ".######..",
        ".##...##.",
        ".##...##.",
        ".##...##.",
        ".##...##.",
        "#######..",
    ],
    "Н": [
        "###...###",
        ".##...##.",
        ".##...##.",
        ".##...##.",
        ".#######.",
        ".##...##.",
        ".##...##.",
        ".##...##.",
        ".##...##.",
        "###...###",
    ],
    "И": [
        "###...###",
        ".##...##.",
        ".##...##.",
        ".##..###.",
        ".##.###..",
        ".###.##..",
        ".##..##..",
        ".##...##.",
        ".##...##.",
        "###...###",
    ],
    "Ц": [
        "###..###.",
        ".##...##.",
        ".##...##.",
        ".##...##.",
        ".##...##.",
        ".##...##.",
        ".##...##.",
        ".##...##.",
        ".##...##.",
        "##########",
    ],
    "Я": [
        "..######.",
        ".##...##.",
        ".##...##.",
        ".##...##.",
        "..######.",
        "...##.##.",
        "..##..##.",
        ".##...##.",
        ".##...##.",
        "###...###",
    ],
}

# Descender for Ц (2px tail at bottom-right inside bar)
TROVE_DESCENDER_TS = (8, 10)  # relative to glyph top-left, 2px wide? handled directly


def add_outline(im: Image.Image, color: tuple[int, int, int], diag: bool = False) -> Image.Image:
    w, h = im.size
    out = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    out.paste(im, (1, 1))
    px = out.load()
    offsets = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if diag:
        offsets += [(-1, -1), (1, -1), (-1, 1), (1, 1)]
    to_set = []
    for y in range(1, h + 1):
        for x in range(1, w + 1):
            if px[x, y][3] == 0:
                continue
            for dx, dy in offsets:
                if px[x + dx, y + dy][3] == 0:
                    to_set.append((x + dx, y + dy))
    for x, y in to_set:
        px[x, y] = (*color, 255)
    return out


def add_drop_shadow(im: Image.Image, color: tuple[int, int, int], dx: int = 1, dy: int = 1) -> Image.Image:
    w, h = im.size
    out = Image.new("RGBA", (w + max(0, dx), h + max(0, dy)), (0, 0, 0, 0))
    px = im.load()
    opx = out.load()
    for y in range(h):
        for x in range(w):
            if px[x, y][3] > 0:
                tx, ty = x + dx, y + dy
                if 0 <= tx < out.width and 0 <= ty < out.height:
                    opx[tx, ty] = (*color, 255)
    out.alpha_composite(im, (0, 0))
    return out


def render_skarbnitsya(tracking: int = 5) -> Image.Image:
    """Render СКАРБНИЦЯ as crisp pixel-art serif letters matching TREASURE TROVE."""
    text = "СКАРБНИЦЯ"
    glyphs = [TROVE_GLYPHS_10[ch] for ch in text]
    widths = [len(g[0]) for g in glyphs]
    total_w = sum(widths) + tracking * (len(glyphs) - 1)
    # Height: 10px body + 2px descender for Ц
    canvas = Image.new("RGBA", (total_w, 12), (0, 0, 0, 0))
    px = canvas.load()
    cx = 0
    for ch, g, gw in zip(text, glyphs, widths):
        for r, row in enumerate(g):
            col = TROVE_GRADIENT_10[r]
            for c, val in enumerate(row):
                if val == "#":
                    px[cx + c, r] = (*col, 255)
        if ch == "Ц":
            # Crisp serif tail dropping 1-2px on the right
            px[cx + 8, 10] = (*MAROON, 255)
            px[cx + 9, 10] = (*MAROON, 255)
        cx += gw + tracking

    # Add solid 1px black outline around all glyphs (4-connected + crisp corners)
    outlined = add_outline(canvas, BLACK, diag=False)
    return outlined.crop(outlined.getbbox())


def cleanup_stray_pixels(im: Image.Image) -> Image.Image:
    """Remove isolated 1px protruding spikes on the silhouette (e.g. jagged edge artifacts)."""
    out = im.copy()
    w, h = out.size
    for _ in range(2):
        src = out.copy()
        spx = src.load()
        opx = out.load()
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                if spx[x, y][3] == 0:
                    continue
                # Count 4-connected opaque neighbors
                n4 = sum(1 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if spx[x + dx, y + dy][3] > 0)
                if n4 <= 1:
                    opx[x, y] = (0, 0, 0, 0)
    return out


def remaster_main_logo(src_logo: Image.Image) -> Image.Image:
    """Restore authentic metallic specular highlights, red-orange bevels, and crisp black contour."""
    im = cleanup_stray_pixels(src_logo.convert("RGBA"))
    w, h = im.size
    px = im.load()

    # Helper to test pixel state
    def is_opaque(x: int, y: int) -> bool:
        return 0 <= x < w and 0 <= y < h and px[x, y][3] > 0

    def rgb(x: int, y: int) -> tuple[int, int, int]:
        return px[x, y][:3] if is_opaque(x, y) else (0, 0, 0)

    def is_fill(x: int, y: int) -> bool:
        return is_opaque(x, y) and px[x, y][:3] != BLACK

    # 1. Remove any stray non-black pixels floating with no fill neighbors
    snapshot = im.copy()
    spx = snapshot.load()
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if spx[x, y][3] > 0 and spx[x, y][:3] != BLACK:
                fn = sum(1 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if spx[x + dx, y + dy][3] > 0 and spx[x + dx, y + dy][:3] != BLACK)
                if fn == 0:
                    px[x, y] = (*BLACK, 255)

    # 2. Restore vivid WHITE specular highlight along TOP inner bevels (matching original f0!)
    #    and promote dark maroon edges transitioning into orange into vivid RED (172,16,0).
    orig = im.copy()
    opx = orig.load()

    def is_fill_o(x: int, y: int) -> bool:
        return 0 <= x < w and 0 <= y < h and opx[x, y][3] > 0 and opx[x, y][:3] != BLACK

    def rgb_o(x: int, y: int) -> tuple[int, int, int]:
        return opx[x, y][:3] if is_fill_o(x, y) else BLACK

    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if not is_fill_o(x, y):
                continue
            c = rgb_o(x, y)
            above_is_fill = is_fill_o(x, y - 1)
            below_is_fill = is_fill_o(x, y + 1)
            left_is_fill = is_fill_o(x - 1, y)
            right_is_fill = is_fill_o(x + 1, y)

            # Top edge of every letter / horizontal bar -> bright specular WHITE rim
            if not above_is_fill and below_is_fill:
                if c in (CREAM, LIGHT_ORANGE, WHITE, ORANGE):
                    px[x, y] = (*WHITE, 255)
            # Continuous top-bevel thickness ONLY directly under a top-edge white rim on broad serifs
            elif (y >= 2 and above_is_fill and not is_fill_o(x, y - 2)
                  and left_is_fill and right_is_fill and c == CREAM):
                px[x, y] = (*WHITE, 255)
            # Promote flat MAROON pixels adjacent to ORANGE/LIGHT_ORANGE into vivid RED (172,16,0)
            if c == MAROON:
                has_warm_neighbor = any(
                    rgb_o(x + dx, y + dy) in (ORANGE, LIGHT_ORANGE, CREAM)
                    for dx, dy in ((-1, 0), (0, -1), (-1, -1))
                )
                has_bottom_or_right_edge = (not below_is_fill) or (not right_is_fill)
                if has_warm_neighbor and not has_bottom_or_right_edge:
                    px[x, y] = (*RED, 255)
                elif has_warm_neighbor and not right_is_fill and below_is_fill:
                    px[x, y] = (*RED, 255)
            # Promote flat bottom-right ORANGE pixels sitting right above MAROON into vivid RED
            elif c == ORANGE:
                if below_is_fill and rgb_o(x, y + 1) == MAROON:
                    px[x, y] = (*RED, 255)

    # 3. Ensure crisp, unbroken 1px BLACK outline around every fill pixel
    outlined = add_outline(im, BLACK, diag=False)
    # Center back onto original canvas size (268x100) so positioning stays identical
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    crop_x = 1
    crop_y = 1
    out.paste(outlined.crop((crop_x, crop_y, crop_x + w, crop_y + h)), (0, 0))
    return out


def nearest_color(rgb: tuple[int, int, int], palette: list[tuple[int, int, int]]) -> tuple[int, int, int]:
    best = palette[0]
    best_d = 10**12
    r, g, b = rgb
    for pr, pg, pb in palette:
        dr, dg, db = r - pr, g - pg, b - pb
        d = 3 * dr * dr + 4 * dg * dg + 2 * db * db
        if d < best_d:
            best_d = d
            best = (pr, pg, pb)
    return best


def resharpen_scaled_logo(im: Image.Image, palette: list[tuple[int, int, int]]) -> Image.Image:
    """After downscaling a logo, re-quantize cleanly, restore top white rim, and enforce 1px black outline."""
    w, h = im.size
    clean = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sp = im.load()
    cp = clean.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = sp[x, y]
            if a >= 135:
                nr, ng, nb = nearest_color((r, g, b), palette)
                cp[x, y] = (nr, ng, nb, 255)

    # Restore crisp top white rim on downscaled logo so it stays razor-sharp
    orig = clean.copy()
    opx = orig.load()
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            c = opx[x, y][:3]
            if opx[x, y][3] == 0 or c == BLACK:
                continue
            above_fill = opx[x, y - 1][3] > 0 and opx[x, y - 1][:3] != BLACK
            below_fill = opx[x, y + 1][3] > 0 and opx[x, y + 1][:3] != BLACK
            if not above_fill and below_fill and c in (CREAM, LIGHT_ORANGE, WHITE, ORANGE):
                cp[x, y] = (*WHITE, 255)
            elif c == MAROON and below_fill and opx[x, y - 1][:3] in (ORANGE, LIGHT_ORANGE):
                cp[x, y] = (*RED, 255)

    # Enforce 1px black outline cleanly
    outlined = add_outline(clean, BLACK, diag=False)
    return outlined.crop((1, 1, 1 + w, 1 + h))


def extract_existing_subtitle(asm: Image.Image, y_start: int = 88) -> Image.Image:
    """Extract only the subtitle sprite from an assembled campaign frame, stripping stray top slivers."""
    sub = asm.crop((0, y_start, asm.width, asm.height)).copy()
    w, h = sub.size
    px = sub.load()
    # Clear any stray 1-2px fragments on the very top rows far left of the subtitle (under bottom of Л)
    for y in range(min(3, h)):
        for x in range(min(45, w)):
            px[x, y] = (0, 0, 0, 0)
    bbox = sub.getbbox()
    if not bbox:
        return Image.new("RGBA", (1, 1), (0, 0, 0, 0))
    return sub.crop(bbox)


def enhance_subtitle(
    sub: Image.Image,
    outline_color: tuple[int, int, int],
    shadow_color: tuple[int, int, int] | None,
    top_highlight: tuple[int, int, int] | None = None,
) -> Image.Image:
    """Re-apply authentic crisp outline, top specular glint, and 1px bottom-right drop shadow."""
    w, h = sub.size
    clean = sub.copy()
    px = clean.load()

    # Optional crisp top inner highlight for better contrast against dark sky
    if top_highlight is not None:
        snap = clean.copy()
        spx = snap.load()
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                if spx[x, y][3] == 0:
                    continue
                c = spx[x, y][:3]
                if c == outline_color or c == BLACK:
                    continue
                above_is_fill = spx[x, y - 1][3] > 0 and spx[x, y - 1][:3] not in (outline_color, BLACK)
                if not above_is_fill:
                    px[x, y] = (*top_highlight, 255)

    # Re-ensure unbroken 1px outline around fill pixels
    outlined = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    outlined.paste(clean, (1, 1))
    opx = outlined.load()
    to_set = []
    for y in range(1, h + 1):
        for x in range(1, w + 1):
            if opx[x, y][3] == 0:
                continue
            c = opx[x, y][:3]
            if c == outline_color or c == BLACK:
                continue
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if opx[x + dx, y + dy][3] == 0:
                    to_set.append((x + dx, y + dy))
    for x, y in to_set:
        opx[x, y] = (*outline_color, 255)

    res = outlined.crop(outlined.getbbox())
    if shadow_color is not None:
        res = add_drop_shadow(res, shadow_color, dx=1, dy=1)
    return res


def add_showdown_flame_outline(im: Image.Image) -> Image.Image:
    """Add the iconic Showdown fiery orange/yellow outer contour around the top logo."""
    w, h = im.size
    pad = 4
    out = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    out.paste(im, (pad, pad))

    def expand_layer(base_img: Image.Image, color: tuple[int, int, int], radius: int = 1, diag: bool = True) -> Image.Image:
        bw, bh = base_img.size
        layer = base_img.copy()
        lpx = layer.load()
        src = base_img.copy()
        spx = src.load()
        offsets = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        if diag:
            offsets += [(-1, -1), (1, -1), (-1, 1), (1, 1)]
        for _ in range(radius):
            to_paint = []
            for y in range(1, bh - 1):
                for x in range(1, bw - 1):
                    if spx[x, y][3] > 0:
                        continue
                    if any(spx[x + dx, y + dy][3] > 0 for dx, dy in offsets):
                        to_paint.append((x, y))
            for x, y in to_paint:
                lpx[x, y] = (*color, 255)
            src = layer.copy()
            spx = src.load()
        return layer

    # Layer 1: deep fiery orange-red (250, 54, 0)
    # Layer 2: golden flame yellow (247, 178, 0)
    silhouette = Image.new("RGBA", out.size, (0, 0, 0, 0))
    sil_px = silhouette.load()
    opx = out.load()
    for y in range(out.height):
        for x in range(out.width):
            if opx[x, y][3] > 0:
                sil_px[x, y] = (0, 0, 0, 255)

    # Outer golden glow (2px) then inner orange-red (1px) then crisp logo on top
    inner_orange = expand_layer(silhouette, (250, 54, 0), radius=1, diag=True)
    outer_gold = expand_layer(inner_orange, (247, 178, 0), radius=1, diag=True)

    composed = Image.new("RGBA", out.size, (0, 0, 0, 0))
    # Keep outer_gold only where inner_orange is transparent
    gx, ix, ox = outer_gold.load(), inner_orange.load(), out.load()
    cx = composed.load()
    for y in range(out.height):
        for x in range(out.width):
            if ox[x, y][3] > 0:
                cx[x, y] = ox[x, y]
            elif ix[x, y][3] > 0 and sil_px[x, y][3] == 0:
                cx[x, y] = (250, 54, 0, 255)
            elif gx[x, y][3] > 0 and ix[x, y][3] == 0:
                cx[x, y] = (247, 178, 0, 255)
    return composed


def save_before_after(before: Image.Image, after: Image.Image, out_path: Path, scale: int = 3) -> None:
    pad = 10
    bg_color = (24, 24, 96, 255)
    cw = max(before.width, after.width)
    ch = max(before.height, after.height)
    sheet = Image.new("RGBA", ((cw + pad * 2) * 2, ch + pad * 2), bg_color)
    sheet.alpha_composite(before, (pad + (cw - before.width) // 2, pad + (ch - before.height) // 2))
    sheet.alpha_composite(after, (cw + pad * 3 + (cw - after.width) // 2, pad + (ch - after.height) // 2))
    sheet.resize((sheet.width * scale, sheet.height * scale), Image.NEAREST).save(out_path)


def color_stats(im: Image.Image, label: str) -> None:
    cols: dict[tuple[int, int, int], int] = {}
    for p in im.getdata():
        if p[3] > 0:
            cols[p[:3]] = cols.get(p[:3], 0) + 1
    total = sum(cols.values())
    w_cnt = cols.get(WHITE, 0)
    r_cnt = cols.get(RED, 0)
    b_cnt = cols.get(BLACK, 0)
    print(f"  {label}: size={im.size}, opaque={total}, colors={len(cols)}, WHITE={w_cnt} ({100*w_cnt/total:.1f}%), RED={r_cnt} ({100*r_cnt/total:.1f}%), BLACK={b_cnt} ({100*b_cnt/total:.1f}%)")


def reassemble_with_pieces(im: Image.Image, pieces: list[dict], base_x: int = -134, base_y: int = -104) -> Image.Image:
    max_px = int(max(pc["posX"] + pc["width"] for pc in pieces if pc["width"] > 1 or pc["height"] > 1))
    max_py = int(max(pc["posY"] + pc["height"] for pc in pieces if pc["width"] > 1 or pc["height"] > 1))
    cw, ch = max(268, max_px - base_x), max(120, max_py - base_y)
    out = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    for pc in pieces:
        if pc["width"] <= 1 and pc["height"] <= 1:
            continue
        crop = im.crop((pc["texX"], pc["texY"], pc["texX"] + pc["width"], pc["texY"] + pc["height"]))
        out.alpha_composite(crop, (int(pc["posX"]) - base_x, int(pc["posY"]) - base_y))
    return out


def scatter_with_pieces(assembled: Image.Image, orig_size: tuple[int, int], pieces: list[dict], base_x: int = -134, base_y: int = -104) -> Image.Image:
    out = Image.new("RGBA", orig_size, (0, 0, 0, 0))
    for pc in pieces:
        if pc["width"] <= 1 and pc["height"] <= 1:
            continue
        dx = int(pc["posX"]) - base_x
        dy = int(pc["posY"]) - base_y
        crop = assembled.crop((dx, dy, dx + pc["width"], dy + pc["height"]))
        out.paste(crop, (pc["texX"], pc["texY"]))
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="Write remastered frames back to work/preview/hud_all/titleScreen and work/patched_anbs.")
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    meta_path = TS_DIR / "metadata.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    frs = [n for n in meta["Node"]["children"][0]["children"] if n["type"] == 10]
    seqs = [n for n in meta["Node"]["children"][0]["children"] if n["type"] == 12]
    frame_to_hash = {}
    for s in seqs:
        h = str(s["body"]["hash_name"])
        for c in s["children"]:
            if c["type"] == 11:
                frame_to_hash.setdefault(c["body"]["frame"], h)

    # 1. Main logo (f0)
    f0_path = TS_DIR / frame_to_hash[0] / "frame_0.png"
    old_f0 = Image.open(f0_path).convert("RGBA")
    new_f0 = remaster_main_logo(old_f0)
    color_stats(old_f0, "BEFORE f0")
    color_stats(new_f0, "AFTER  f0")
    save_before_after(old_f0, new_f0, OUT_DIR / "compare_f0_lytsar_lopaty.png", scale=3)

    # 2. f13 (СКАРБНИЦЯ)
    f13_path = TS_DIR / frame_to_hash[13] / "frame_13.png"
    old_f13 = Image.open(f13_path).convert("RGBA")
    f13_orig = Image.open(PREVIEW_OLD / "titleScreen_f13_orig.png").convert("RGBA")
    new_f13 = Image.new("RGBA", (268, 120), (0, 0, 0, 0))
    new_f13.alpha_composite(new_f0, (0, 0))

    bar_bg = Image.new("RGBA", (268, 24), (0, 0, 0, 0))
    bar_bg.paste(f13_orig.crop((0, 96, 268, 99)), (0, 0))
    bar_bg.paste(f13_orig.crop((0, 113, 268, 116)), (0, 17))
    bar_bg.paste(f13_orig.crop((0, 99, 16, 113)), (0, 3))
    bar_bg.paste(f13_orig.crop((250, 99, 268, 113)), (250, 3))

    skarb = render_skarbnitsya(tracking=11)
    if skarb.width > 224:
        skarb = render_skarbnitsya(tracking=9)
    sk_x = 16 + (234 - skarb.width) // 2
    sk_y = 3 + (14 - skarb.height) // 2
    bar_bg.alpha_composite(skarb, (sk_x, sk_y))
    # Keep top/bottom horizontal bars razor-sharp
    bar_bg.paste(f13_orig.crop((0, 96, 268, 99)), (0, 0))
    bar_bg.paste(f13_orig.crop((0, 113, 268, 116)), (0, 17))
    new_f13.paste(bar_bg, (0, 96))
    save_before_after(old_f13, new_f13, OUT_DIR / "compare_f13_skarbnitsya.png", scale=3)
    print(f"  f13 СКАРБНИЦЯ pixel glyph sprite: {skarb.size} at ({sk_x}, {96 + sk_y})")

    # 3. Campaign logos (f9 Hope, f4 Plague, f7 Specter, f11 King)
    #    Use a SINGLE CONTIGUOUS full-frame canvas (no old English `pieces` tiling ->
    #    eliminates the rectangular cutout hole on the left side of Л!).
    bbox_f0 = new_f0.getbbox()
    logo_tight_f0 = new_f0.crop((max(0, bbox_f0[0] - 1), max(0, bbox_f0[1] - 1), min(new_f0.width, bbox_f0[2] + 1), min(new_f0.height, bbox_f0[3] + 1)))
    logo_fit_raw = logo_tight_f0.resize((216, 84), Image.BOX)
    logo_fit = resharpen_scaled_logo(logo_fit_raw, GOLD_PALETTE)
    logo_x, logo_y = (268 - logo_fit.width) // 2, 4

    campaign_styles = {
        9: ("hope", BLACK, BLACK, (164, 232, 252)),
        4: ("plague", (34, 18, 59), (34, 18, 59), (188, 248, 24)),
        7: ("specter", BLACK, (54, 9, 0), (252, 120, 64)),
        11: ("king", BLACK, BLACK, WHITE),
    }

    remastered_sheet_imgs = [("f13", new_f13)]
    for fi in (9, 4, 7, 11):
        label, outline_col, shadow_col, top_hl = campaign_styles[fi]
        fp = TS_DIR / frame_to_hash[fi] / f"frame_{fi}.png"
        old_tex = Image.open(fp).convert("RGBA")
        vb = [c for c in frs[fi]["children"] if c["type"] == 2][0]["body"]
        pieces = vb["pieces"]
        old_asm = reassemble_with_pieces(old_tex, pieces)
        old_sub = extract_existing_subtitle(old_asm, y_start=88)
        new_sub = enhance_subtitle(old_sub, outline_col, shadow_col, top_hl)

        # Build single contiguous 268x122 frame (no cutout holes anywhere!)
        cw, ch = 268, 122
        new_asm = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        new_asm.alpha_composite(logo_fit, (logo_x, logo_y))
        sx = (cw - new_sub.width) // 2
        sy = min(ch - new_sub.height - 2, max(89, 88 + (ch - 88 - new_sub.height) // 2))
        new_asm.alpha_composite(new_sub, (sx, sy))

        save_before_after(old_asm, new_asm, OUT_DIR / f"compare_f{fi}_{label}.png", scale=3)
        remastered_sheet_imgs.append((f"f{fi}", new_asm))
        if args.apply:
            new_asm.save(fp)
            nv = vb["num_verts"]
            new_pieces = [{"posX": -134.0, "posY": -104.0, "texX": 0, "texY": 0, "width": cw, "height": ch}]
            for _ in range(nv - 1):
                new_pieces.append({"posX": 0.0, "posY": 0.0, "texX": 0, "texY": 0, "width": 1, "height": 1})
            vb["pieces"] = new_pieces

    # Combined sheet of all 5 remastered title screens
    scale = 2
    cell_w, cell_h = 290 * scale, 136 * scale
    sheet = Image.new("RGBA", (cell_w * 2, cell_h * 3), (24, 24, 96, 255))
    for idx, (_, img) in enumerate(remastered_sheet_imgs):
        col, row = idx % 2, idx // 2
        scaled = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
        ox = col * cell_w + (cell_w - scaled.width) // 2
        oy = row * cell_h + (cell_h - scaled.height) // 2
        sheet.alpha_composite(scaled, (ox, oy))
    sheet.save(OUT_DIR / "all_5_remastered_preview.png")

    # 4. Showdown Battle logo (titleScreenBattle.anb frame_3)
    SHOWDOWN_PALETTE = [
        BLACK,
        MAROON,
        (146, 18, 0),
        RED,
        ORANGE,
        (229, 90, 18),
        (247, 178, 0),
        (250, 54, 0),
        (250, 182, 0),
        (250, 214, 130),
        (252, 56, 0),
        LIGHT_ORANGE,
        (252, 216, 132),
        CREAM,
        (252, 252, 252),
        (255, 255, 255),
    ]
    orig_battle_f3 = wflz.reassemble_frame(wflz.get_nodes(10, wflz.load_anb(ORIG_BATTLE_ANB)["Node"], [])[3])
    old_battle_f3 = wflz.reassemble_frame(wflz.get_nodes(10, wflz.load_anb(LOC_BATTLE_ANB)["Node"], [])[3])

    # Keep the bottom СУТИЧКА word from our localized frame, replace top with fiery-outlined remastered logo
    sutychka_crop = old_battle_f3.crop((0, 74, old_battle_f3.width, old_battle_f3.height))
    sutychka_bbox = sutychka_crop.getbbox()
    sutychka = sutychka_crop.crop(sutychka_bbox)

    top_tight = new_f0.crop(new_f0.getbbox())
    top_w = 198
    top_h = round(top_tight.height * (top_w / top_tight.width))
    top_scaled = resharpen_scaled_logo(top_tight.resize((top_w, top_h), Image.BOX), SHOWDOWN_PALETTE)
    top_fiery = add_showdown_flame_outline(top_scaled)

    canvas_w, canvas_h = 288, 152
    new_battle = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    new_battle.alpha_composite(top_fiery, ((canvas_w - top_fiery.width) // 2, 0))
    new_battle.alpha_composite(sutychka, ((canvas_w - sutychka.width) // 2, canvas_h - 1 - sutychka.height))

    # 3-up comparison: ORIGINAL | BEFORE | AFTER
    pad = 10
    cmp_w = max(orig_battle_f3.width, old_battle_f3.width, new_battle.width)
    cmp_h = max(orig_battle_f3.height, old_battle_f3.height, new_battle.height)
    tri = Image.new("RGBA", ((cmp_w + pad * 2) * 3, cmp_h + pad * 2), (24, 24, 96, 255))
    for i, im in enumerate((orig_battle_f3, old_battle_f3, new_battle)):
        tri.alpha_composite(im, (i * (cmp_w + pad * 2) + pad + (cmp_w - im.width) // 2, pad + (cmp_h - im.height) // 2))
    tri.resize((tri.width * 2, tri.height * 2), Image.NEAREST).save(OUT_DIR / "compare_battle_showdown.png")

    if args.apply:
        new_f0.save(f0_path)
        new_f13.save(f13_path)
        meta_path.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
        mb = wflz.load_anb(ORIG_BATTLE_ANB)
        f3 = wflz.get_nodes(10, mb["Node"], [])[3]
        wflz.set_frame_image(f3, new_battle, pos_origin=(-142.0, -118.0), update_bounds=True)
        wflz.save_anb(mb, LOC_BATTLE_ANB)
        print("Applied remastered frames and saved patched titleScreenBattle.anb!")

    print(f"Saved all comparison previews to {OUT_DIR}")


if __name__ == "__main__":
    main()
