#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Patch Ukrainian ЛИЦАР ЛОПАТИ logo + all 5 Ukrainian subtitles into titleScreen.anb."""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ARTIFACT_DIR = Path(r"C:\Users\nyaks\.gemini\antigravity-cli\brain\3e061550-6610-4418-b774-e53005e46c2a")
TS_DIR = Path("work/preview/hud_all/titleScreen")
LOGO_F0 = TS_DIR / "1313162854/frame_0.png"
PREVIEW_DIR = Path("work/preview/hud_all")

GOLD_PALETTE = [
    (140, 24, 0),
    (172, 16, 0),
    (228, 96, 24),
    (252, 160, 72),
    (252, 224, 180),
    (252, 248, 252),
]

CAMPAIGNS = {
    13: {
        "label": "trove",
        "src": ARTIFACT_DIR / "skarbnitsya_subtitle_1797629884554.jpg",
        "outline": (0, 0, 0),
        "palette": GOLD_PALETTE,
    },
    9: {
        "label": "hope",
        "src": ARTIFACT_DIR / "shovel_of_hope_ukrainian_subtitle_1797629895598.jpg",
        "outline": (0, 0, 0),
        "palette": [
            (0, 0, 196),
            (0, 64, 88),
            (0, 120, 252),
            (56, 192, 252),
            (164, 232, 252),
        ],
        "target_h": 20,
        "max_w": 168,
        "x_scale": 1.08,
        "dark_thresh": 44,
        "y_top": 89,
        "x_center": 144,
    },
    4: {
        "label": "plague",
        "src": ARTIFACT_DIR / "chuma_tiney_subtitle_1797629890249.jpg",
        "outline": (34, 18, 59),
        "palette": [
            (0, 120, 0),
            (0, 184, 0),
            (188, 248, 24),
        ],
        "target_h": 21,
        "max_w": 158,
        "x_scale": 1.24,
        "dark_thresh": 36,
        "bright_boost": 1.18,
        "y_top": 89,
        "x_center": 142,
    },
    7: {
        "label": "specter",
        "src": ARTIFACT_DIR / "prymara_muk_subtitle_1797629888999.jpg",
        "outline": (0, 0, 0),
        "palette": [
            (140, 24, 0),
            (172, 0, 40),
            (228, 0, 96),
            (252, 56, 0),
        ],
        "target_h": 20,
        "max_w": 182,
        "x_scale": 1.10,
        "dark_thresh": 30,
        "bright_boost": 1.28,
        "y_top": 89,
        "x_center": 142,
    },
    11: {
        "label": "king",
        "src": ARTIFACT_DIR / "korol_kart_subtitle_1797629885798.jpg",
        "outline": (0, 0, 0),
        "palette": GOLD_PALETTE,
        "target_h": 20,
        "max_w": 172,
        "x_scale": 1.14,
        "dark_thresh": 40,
        "y_top": 89,
        "x_center": 140,
    },
}


def is_magenta(r: int, g: int, b: int) -> bool:
    if r > 155 and b > 155 and g < 130:
        if (r - g) > 65 and (b - g) > 65:
            return True
    dist = math.sqrt((r - 255) ** 2 + g ** 2 + (b - 255) ** 2)
    return dist < 135


def color_dist_sq(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> int:
    return (c1[0] - c2[0]) ** 2 + (c1[1] - c2[1]) ** 2 + (c1[2] - c2[2]) ** 2


def nearest_color(rgb: tuple[int, int, int], palette: list[tuple[int, int, int]]) -> tuple[int, int, int]:
    return min(palette, key=lambda c: color_dist_sq(rgb, c))


def add_letter_tracking(im: Image.Image, extra_px: int) -> Image.Image:
    """Insert extra_px of transparent spacing in every empty vertical column gap between glyphs."""
    if extra_px <= 0:
        return im
    w, h = im.size
    px = im.load()
    is_empty = [all(px[x, y][3] == 0 for y in range(h)) for x in range(w)]
    # Find non-empty column runs (individual letters)
    runs: list[tuple[int, int]] = []
    x = 0
    while x < w:
        if is_empty[x]:
            x += 1
            continue
        x0 = x
        while x < w and not is_empty[x]:
            x += 1
        runs.append((x0, x))
    if len(runs) <= 1:
        return im
    # Keep proportional gap: original gap + extra_px
    parts = []
    total_w = 0
    for i, (x0, x1) in enumerate(runs):
        crop = im.crop((x0, 0, x1, h))
        parts.append((crop, 0 if i == 0 else (x0 - runs[i - 1][1]) + extra_px))
        total_w += (x1 - x0) + (0 if i == 0 else (x0 - runs[i - 1][1]) + extra_px)
    out = Image.new("RGBA", (total_w, h), (0, 0, 0, 0))
    cx = 0
    for crop, gap in parts:
        cx += gap
        out.paste(crop, (cx, 0))
        cx += crop.width
    return out


def extract_subtitle_sprite(
    src_path: Path,
    target_h: int,
    max_w: int,
    palette: list[tuple[int, int, int]],
    outline: tuple[int, int, int],
    dark_thresh: int = 44,
    x_scale: float = 1.0,
    bright_boost: float = 1.0,
    tracking: int = 0,
    add_outline: bool = True,
) -> Image.Image:
    raw = Image.open(src_path).convert("RGB")
    w, h = raw.size
    rpx = raw.load()

    mask = [[False] * w for _ in range(h)]
    min_x, min_y, max_x, max_y = w, h, -1, -1
    for y in range(h):
        for x in range(w):
            r, g, b = rpx[x, y]
            if not is_magenta(r, g, b):
                mask[y][x] = True
                if x < min_x:
                    min_x = x
                if x > max_x:
                    max_x = x
                if y < min_y:
                    min_y = y
                if y > max_y:
                    max_y = y

    if max_x < min_x:
        raise RuntimeError(f"No foreground pixels found in {src_path}")

    cleaned = Image.new("RGBA", (max_x - min_x + 1, max_y - min_y + 1), (0, 0, 0, 0))
    cpx = cleaned.load()
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            if not mask[y][x]:
                continue
            r, g, b = rpx[x, y]
            if b > 90 and r > 90 and g < 60 and (r - g) > 50 and (b - g) > 50:
                continue
            if max(r, g, b) < 95 and b > g + 25 and r > g + 25:
                cpx[x - min_x, y - min_y] = (outline[0], outline[1], outline[2], 255)
            else:
                cpx[x - min_x, y - min_y] = (r, g, b, 255)

    cleaned = cleaned.crop(cleaned.getbbox())

    cw, ch = cleaned.size
    out_h = target_h
    out_w = max(1, round(cw * (out_h / ch) * x_scale))
    if out_w > max_w:
        out_w = max_w
        out_h = max(1, round(ch * (out_w / (cw * x_scale))))

    out = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    opx = out.load()
    sx_step = cw / out_w
    sy_step = ch / out_h
    src_px = cleaned.load()

    for oy in range(out_h):
        y0 = int(oy * sy_step)
        y1 = max(y0 + 1, min(ch, int((oy + 1) * sy_step)))
        for ox in range(out_w):
            x0 = int(ox * sx_step)
            x1 = max(x0 + 1, min(cw, int((ox + 1) * sx_step)))
            total = (x1 - x0) * (y1 - y0)
            rs = gs = bs = cnt = 0
            bright_cnt = 0
            bright_rs = bright_gs = bright_bs = 0
            for yy in range(y0, y1):
                for xx in range(x0, x1):
                    r, g, b, a = src_px[xx, yy]
                    if a > 0:
                        cnt += 1
                        rs += r
                        gs += g
                        bs += b
                        if max(r, g, b) >= dark_thresh + 20:
                            bright_cnt += 1
                            bright_rs += r
                            bright_gs += g
                            bright_bs += b
            if cnt / total < 0.42:
                continue
            # Prefer interior color when cell straddles outline + fill (keeps letters vibrant!)
            if bright_cnt / cnt >= 0.48:
                avg_r = bright_rs / bright_cnt
                avg_g = bright_gs / bright_cnt
                avg_b = bright_bs / bright_cnt
                if bright_boost != 1.0:
                    avg_r = min(255.0, avg_r * bright_boost)
                    avg_g = min(255.0, avg_g * bright_boost)
                    avg_b = min(255.0, avg_b * bright_boost)
                if avg_b > avg_g + 65 and avg_r > avg_g + 65 and avg_g < 100:
                    opx[ox, oy] = (outline[0], outline[1], outline[2], 255)
                else:
                    nr, ng, nb = nearest_color((round(avg_r), round(avg_g), round(avg_b)), palette)
                    opx[ox, oy] = (nr, ng, nb, 255)
            else:
                opx[ox, oy] = (outline[0], outline[1], outline[2], 255)

    # Apply letter tracking BEFORE adding the 1px border so letters don't fuse
    if tracking > 0:
        # Remove outer outline pixels first so each letter stands cleanly before adding gap
        out = add_letter_tracking(out, tracking)

    if add_outline:
        ow, oh = out.size
        padded = Image.new("RGBA", (ow + 2, oh + 2), (0, 0, 0, 0))
        padded.paste(out, (1, 1))
        ppx = padded.load()
        to_outline = []
        for y in range(1, oh + 1):
            for x in range(1, ow + 1):
                r, g, b, a = ppx[x, y]
                if a == 0 or (r, g, b) == outline:
                    continue
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if ppx[x + dx, y + dy][3] == 0:
                        to_outline.append((x + dx, y + dy))
        for x, y in to_outline:
            ppx[x, y] = (outline[0], outline[1], outline[2], 255)
        out = padded.crop(padded.getbbox())

    return out


def reassemble(im: Image.Image, pieces: list[dict], base_x: int = -134, base_y: int = -104, w: int = 268, h: int = 122) -> Image.Image:
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for pc in pieces:
        if pc["width"] <= 1 and pc["height"] <= 1:
            continue
        crop = im.crop((pc["texX"], pc["texY"], pc["texX"] + pc["width"], pc["texY"] + pc["height"]))
        out.alpha_composite(crop, (int(pc["posX"]) - base_x, int(pc["posY"]) - base_y))
    return out


def scatter(assembled: Image.Image, orig_size: tuple[int, int], pieces: list[dict], base_x: int = -134, base_y: int = -104) -> Image.Image:
    out = Image.new("RGBA", orig_size, (0, 0, 0, 0))
    for pc in pieces:
        if pc["width"] <= 1 and pc["height"] <= 1:
            continue
        dx = int(pc["posX"]) - base_x
        dy = int(pc["posY"]) - base_y
        crop = assembled.crop((dx, dy, dx + pc["width"], dy + pc["height"]))
        out.paste(crop, (pc["texX"], pc["texY"]))
    return out


def build_coverage_mask(pieces: list[dict], base_x: int, base_y: int, cw: int, ch: int) -> Image.Image:
    cov = Image.new("L", (cw, ch), 0)
    for pc in pieces:
        if pc["width"] <= 1 and pc["height"] <= 1:
            continue
        dx = int(pc["posX"]) - base_x
        dy = int(pc["posY"]) - base_y
        cov.paste(255, (dx, dy, dx + pc["width"], dy + pc["height"]))
    return cov


def count_uncovered(sprite: Image.Image, x0: int, y0: int, cov: Image.Image) -> int:
    spx = sprite.load()
    cpx = cov.load()
    cw, ch = cov.size
    lost = 0
    for y in range(sprite.height):
        for x in range(sprite.width):
            if spx[x, y][3] == 0:
                continue
            tx, ty = x0 + x, y0 + y
            if tx < 0 or ty < 0 or tx >= cw or ty >= ch or cpx[tx, ty] == 0:
                lost += 1
    return lost


def save_preview(asm: Image.Image, out_path: Path, scale: int = 3) -> None:
    pad = 10
    bg = Image.new("RGBA", (asm.width + pad * 2, asm.height + pad * 2), (24, 24, 96, 255))
    bg.alpha_composite(asm, (pad, pad))
    bg.resize((bg.width * scale, bg.height * scale), Image.NEAREST).save(out_path)


def main() -> None:
    logo = Image.open(LOGO_F0).convert("RGBA")  # 268x100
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

    previews: list[tuple[str, Image.Image]] = []

    # 1. Patch f13 (Treasure Trove -> СКАРБНИЦЯ) with crisp tracking + wider serif proportions
    f13_path = TS_DIR / frame_to_hash[13] / "frame_13.png"
    f13_orig = Image.open(PREVIEW_DIR / "titleScreen_f13_orig.png").convert("RGBA")
    f13_new = Image.new("RGBA", (268, 120), (0, 0, 0, 0))
    f13_new.alpha_composite(logo, (0, 0))

    bar_bg = Image.new("RGBA", (268, 24), (0, 0, 0, 0))
    bar_bg.paste(f13_orig.crop((0, 96, 268, 99)), (0, 0))
    bar_bg.paste(f13_orig.crop((0, 113, 268, 116)), (0, 17))
    bar_bg.paste(f13_orig.crop((0, 99, 16, 113)), (0, 3))
    bar_bg.paste(f13_orig.crop((250, 99, 268, 113)), (250, 3))

    sub13 = extract_subtitle_sprite(
        CAMPAIGNS[13]["src"],
        target_h=12,
        max_w=175,
        palette=CAMPAIGNS[13]["palette"],
        outline=CAMPAIGNS[13]["outline"],
        dark_thresh=52,
        x_scale=1.28,
        bright_boost=1.08,
        tracking=0,
        add_outline=True,
    )
    # Add uniform 4px tracking between letters cleanly!
    sub13_spaced = add_letter_tracking(sub13, 4)
    if sub13_spaced.width > 226:
        sub13_spaced = add_letter_tracking(sub13, 2)
    sub13 = sub13_spaced
    sub13_x = 16 + (234 - sub13.width) // 2
    sub13_y = 3 + (14 - sub13.height) // 2
    bar_bg.alpha_composite(sub13, (sub13_x, sub13_y))
    # Keep top & bottom gold lines razor-sharp
    bar_bg.paste(f13_orig.crop((0, 96, 268, 99)), (0, 0))
    bar_bg.paste(f13_orig.crop((0, 113, 268, 116)), (0, 17))

    f13_new.paste(bar_bg, (0, 96))
    f13_new.save(f13_path)

    v13 = [c for c in frs[13]["children"] if c["type"] == 2][0]
    assert v13["body"]["num_verts"] == 14 and v13["body"]["hash_size"] == 224
    pieces13 = [{"posX": -134.0, "posY": -104.0, "texX": 0, "texY": 0, "width": 268, "height": 120}]
    for _ in range(13):
        pieces13.append({"posX": 0.0, "posY": 0.0, "texX": 0, "texY": 0, "width": 1, "height": 1})
    v13["body"]["pieces"] = pieces13
    meta_path.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")

    save_preview(f13_new, PREVIEW_DIR / "f13_treasure_trove_preview.png")
    previews.append(("f13 СКАРБНИЦЯ", f13_new))
    print(f"Patched f13 (trove): sub={sub13.size} at ({sub13_x}, {96 + sub13_y}) -> {f13_path}")

    # 2. Patch campaign logos: f4, f7, f9, f11
    # Size logo_fit to 212x83 at (23, 5) so right leg of И stays 100% intact inside x<=235!
    logo_fit = logo.crop((14, 2, 254, 98)).resize((212, 83), Image.BOX)
    logo_x, logo_y = 23, 5

    for fi in (9, 4, 7, 11):
        cfg = CAMPAIGNS[fi]
        label = cfg["label"]
        fp = TS_DIR / frame_to_hash[fi] / f"frame_{fi}.png"
        orig_im = Image.open(PREVIEW_DIR / f"titleScreen_f{fi}_orig.png").convert("RGBA")
        vb = [c for c in frs[fi]["children"] if c["type"] == 2][0]["body"]
        pieces = vb["pieces"]

        base_x, base_y = -134, -104
        max_px = int(max(pc["posX"] + pc["width"] for pc in pieces if pc["width"] > 1 or pc["height"] > 1))
        max_py = int(max(pc["posY"] + pc["height"] for pc in pieces if pc["width"] > 1 or pc["height"] > 1))
        cw, ch = max(268, max_px - base_x), max(120, max_py - base_y)
        cov = build_coverage_mask(pieces, base_x, base_y, cw, ch)

        best = None
        for th in range(cfg["target_h"], 13, -1):
            sp = extract_subtitle_sprite(
                cfg["src"],
                target_h=th,
                max_w=cfg["max_w"],
                palette=cfg["palette"],
                outline=cfg["outline"],
                dark_thresh=cfg.get("dark_thresh", 44),
                x_scale=cfg.get("x_scale", 1.0),
                bright_boost=cfg.get("bright_boost", 1.0),
                add_outline=True,
            )
            pref_x = cfg["x_center"] - sp.width // 2
            pref_y = cfg["y_top"]
            found = None
            for dy in (0, -1, 1, -2, 2, -3):
                for dx in (0, -2, 2, -4, 4, -8, 8, -12, 12, -16, 16, -20, 20, 24, -24):
                    tx = pref_x + dx
                    ty = pref_y + dy
                    if ty < 87:
                        continue
                    lost = count_uncovered(sp, tx, ty, cov)
                    if lost == 0:
                        found = (sp, tx, ty, lost)
                        break
                if found:
                    break
            if found:
                best = found
                break
            elif best is None:
                best = (sp, pref_x, pref_y, count_uncovered(sp, pref_x, pref_y, cov))

        sub_sp, sx, sy, lost = best

        clean_asm = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        clean_asm.alpha_composite(logo_fit, (logo_x, logo_y))
        clean_asm.alpha_composite(sub_sp, (sx, sy))

        scattered = scatter(clean_asm, orig_im.size, pieces, base_x=base_x, base_y=base_y)
        scattered.save(fp)

        verified_asm = reassemble(scattered, pieces, base_x=base_x, base_y=base_y, w=cw, h=ch)
        save_preview(verified_asm, PREVIEW_DIR / f"f{fi}_{label}_preview.png")
        previews.append((f"f{fi} {label}", verified_asm))
        print(f"Patched f{fi} ({label}): sub={sub_sp.size} at ({sx},{sy}) lost_sub_px={lost} -> {fp}")

    scale = 2
    cell_w = 290 * scale
    cell_h = 136 * scale
    sheet = Image.new("RGBA", (cell_w * 2, cell_h * 3), (24, 24, 96, 255))
    for idx, (_, img) in enumerate(previews):
        col = idx % 2
        row = idx // 2
        scaled = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
        ox = col * cell_w + (cell_w - scaled.width) // 2
        oy = row * cell_h + (cell_h - scaled.height) // 2
        sheet.alpha_composite(scaled, (ox, oy))
    sheet_path = PREVIEW_DIR / "all_5_title_screens_preview.png"
    sheet.save(sheet_path)
    print(f"Saved combined preview -> {sheet_path}")


if __name__ == "__main__":
    main()
