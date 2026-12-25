#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract, chroma-key (corner flood-fill), downsample, and exact-palette-quantize
the high-res V2 Ukrainian logos from work/preview/Localized_PNGsV2/.

Uses flood-fill from image borders so dark interior letter fills (like blue in
Лопата Надії or dark purple in Чума Тіней) are NEVER accidentally punched out.

Produces side-by-side Original vs V2 previews in work/preview/v2_remastered/.
Pass --apply to write into work/preview/hud_all/titleScreen/ (single contiguous
full-frame pieces — zero cutout holes!) and work/patched_anbs/global/menus/titleScreenBattle.anb.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import deque
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import wflz  # noqa: E402

V2_DIR = ROOT / "work/preview/Localized_PNGsV2"
ORIG_TS_ANB = ROOT / "work/unpacked/global/menus/titleScreen.anb"
ORIG_BATTLE_ANB = ROOT / "work/unpacked/global/menus/titleScreenBattle.anb"
TS_DIR = ROOT / "work/preview/hud_all/titleScreen"
LOC_BATTLE_ANB = ROOT / "work/patched_anbs/global/menus/titleScreenBattle.anb"
OUT_DIR = ROOT / "work/preview/v2_remastered"


def extract_palette(im: Image.Image) -> list[tuple[int, int, int]]:
    cols = set()
    for px in im.getdata():
        if px[3] > 128:
            cols.add(px[:3])
    return sorted(cols)


def color_dist(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> float:
    return math.sqrt((c1[0] - c2[0]) ** 2 + (c1[1] - c2[1]) ** 2 + (c1[2] - c2[2]) ** 2)


def nearest_palette(rgb: tuple[int, int, int], palette: list[tuple[int, int, int]]) -> tuple[int, int, int]:
    r, g, b = rgb
    best = palette[0]
    best_d = 10**12
    for pr, pg, pb in palette:
        dr, dg, db = r - pr, g - pg, b - pb
        d = 3 * dr * dr + 4 * dg * dg + 2 * db * db
        if d < best_d:
            best_d = d
            best = (pr, pg, pb)
    return best


def sample_corner_bg(im: Image.Image) -> tuple[int, int, int]:
    w, h = im.size
    pts = [
        (4, 4), (w - 5, 4), (4, h - 5), (w - 5, h - 5),
        (w // 2, 4), (w // 2, h - 5), (4, h // 2), (w - 5, h // 2),
    ]
    rs = [im.getpixel(p)[0] for p in pts]
    gs = [im.getpixel(p)[1] for p in pts]
    bs = [im.getpixel(p)[2] for p in pts]
    return (round(sum(rs) / len(rs)), round(sum(gs) / len(gs)), round(sum(bs) / len(bs)))


def remove_bg_floodfill(src_path: Path, bg_tol: float = 42.0, magenta_mode: bool = False) -> Image.Image:
    """Remove solid background from borders via BFS flood-fill, plus remove interior background holes."""
    im = Image.open(src_path).convert("RGB")
    w, h = im.size
    px = im.load()
    bg = sample_corner_bg(im)

    def is_bg(r: int, g: int, b: int) -> bool:
        if magenta_mode:
            if r > 150 and b > 150 and g < 115 and (r - g) > 60 and (b - g) > 60:
                return True
            return color_dist((r, g, b), bg) < 115
        return color_dist((r, g, b), bg) < bg_tol

    # For magenta or distinct navy blue, also knock out enclosed interior letter counters (like inside О, А, Р, П)
    # since none of our gold/orange/green/crimson/bright-blue logo fills match the dark navy/magenta background!
    mask = Image.new("L", (w, h), 255)
    mpx = mask.load()

    if magenta_mode:
        for y in range(h):
            for x in range(w):
                if is_bg(*px[x, y]):
                    mpx[x, y] = 0
    else:
        # For navy backgrounds, remove all pixels matching background RGB (tight tolerance),
        # EXCEPT preserve genuine saturated bright blue inside Лопата Надії (where B >> R,G and B > 115)
        for y in range(h):
            for x in range(w):
                r, g, b = px[x, y]
                if is_bg(r, g, b):
                    mpx[x, y] = 0

    # Extra border flood-fill with slightly looser tolerance to clean JPEG halo around outer edge
    visited = [[False] * w for _ in range(h)]
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        for y in (0, h - 1):
            if mpx[x, y] == 0:
                visited[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not visited[y][x] and mpx[x, y] == 0:
                visited[y][x] = True
                q.append((x, y))

    halo_tol = 95.0 if magenta_mode else 58.0
    while q:
        cx, cy = q.popleft()
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                r, g, b = px[nx, ny]
                # Stop at pure black outline or bright letter pixels
                if (magenta_mode and r > 120 and b > 120 and g < 85) or (not magenta_mode and color_dist((r, g, b), bg) < halo_tol and max(r, g, b) < 110):
                    visited[ny][nx] = True
                    mpx[nx, ny] = 0
                    q.append((nx, ny))

    rgba = im.convert("RGBA")
    rgba.putalpha(mask)

    # Despill subtle background tint on dark outline pixels adjacent to transparency
    rpx = rgba.load()
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            r, g, b, a = rpx[x, y]
            if a == 0:
                continue
            if magenta_mode:
                if b > r + 20 and b > g + 25 and max(r, g, b) < 120:
                    rpx[x, y] = (0, 0, 0, 255)
            else:
                # Dark bluish JPEG fringe next to transparent background -> black outline
                if b > r + 18 and b > g + 18 and max(r, g, b) < 105:
                    if any(mpx[x + dx, y + dy] == 0 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                        rpx[x, y] = (0, 0, 0, 255)

    bbox = rgba.getbbox()
    if not bbox:
        raise RuntimeError(f"Empty foreground after bg removal: {src_path}")
    return rgba.crop(bbox)


def downsample_and_quantize(
    fg: Image.Image,
    target_w: int,
    target_h: int,
    palette: list[tuple[int, int, int]],
    outline_color: tuple[int, int, int] = (0, 0, 0),
    magenta_mode: bool = False,
) -> Image.Image:
    """Crisp downsampling to native resolution with exact palette quantization and clean alpha."""
    cw, ch = fg.size
    # Keep aspect ratio fitting comfortably inside (target_w - 2) x (target_h - 2) for clean 1px outer margin
    fit_w = target_w - 2
    fit_h = target_h - 2
    scale = min(fit_w / cw, fit_h / ch)
    nw = max(1, round(cw * scale))
    nh = max(1, round(ch * scale))

    small = fg.resize((nw, nh), Image.BOX)
    spx = small.load()

    out = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    opx = out.load()
    ox = (target_w - nw) // 2
    oy = (target_h - nh) // 2

    for y in range(nh):
        for x in range(nw):
            r, g, b, a = spx[x, y]
            if a < 140:
                continue
            # Suppress any lingering magenta fringe after downsampling
            if magenta_mode and b > g + 50 and r > g + 40 and g < 110:
                continue
            nr, ng, nb = nearest_palette((r, g, b), palette)
            opx[ox + x, oy + y] = (nr, ng, nb, 255)

    # Remove tiny isolated 1px stray dust specks left from JPEG edges
    snap = out.copy()
    sn = snap.load()
    for y in range(1, target_h - 1):
        for x in range(1, target_w - 1):
            if sn[x, y][3] == 0:
                continue
            n4 = sum(1 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if sn[x + dx, y + dy][3] > 0)
            if n4 == 0:
                opx[x, y] = (0, 0, 0, 0)

    # Ensure crisp continuous 1px outline around fill pixels where transparent
    snap2 = out.copy()
    sn2 = snap2.load()
    to_outline = []
    for y in range(1, target_h - 1):
        for x in range(1, target_w - 1):
            if sn2[x, y][3] > 0:
                continue
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nb = sn2[x + dx, y + dy]
                if nb[3] > 0 and nb[:3] != outline_color and nb[:3] != (0, 0, 0):
                    to_outline.append((x, y))
                    break
    for x, y in to_outline:
        opx[x, y] = (*outline_color, 255)

    return out


def save_compare(orig: Image.Image, loc: Image.Image, out_path: Path, scale: int = 3) -> None:
    pad = 10
    bg = (24, 24, 96, 255)
    cw = max(orig.width, loc.width)
    ch = max(orig.height, loc.height)
    sheet = Image.new("RGBA", ((cw + pad * 2) * 2, ch + pad * 2), bg)
    sheet.alpha_composite(orig, (pad + (cw - orig.width) // 2, pad + (ch - orig.height) // 2))
    sheet.alpha_composite(loc, (cw + pad * 3 + (cw - loc.width) // 2, pad + (ch - loc.height) // 2))
    sheet.resize((sheet.width * scale, sheet.height * scale), Image.NEAREST).save(out_path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="Write V2 frames into work/preview/hud_all/titleScreen (single contiguous pieces).")
    parser.add_argument("--skip-battle", action="store_true", help="Do not overwrite titleScreenBattle.anb (useful until ПОЄДИНОК vs СУТИЧКА is decided).")
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    m_orig = wflz.load_anb(ORIG_TS_ANB)
    frs_orig = wflz.get_nodes(10, m_orig["Node"], [])

    jobs = [
        (0, "00_shovel_knight", V2_DIR / "orig_00_shovel_knight.png", (268, 100), (0, 0, 0), True, 90.0),
        (13, "13_treasure_trove", V2_DIR / "orig_13_treasure_trove.jpeg", (268, 120), (0, 0, 0), False, 40.0),
        (9, "09_shovel_of_hope", V2_DIR / "orig_09_shovel_of_hope.jpeg", (268, 124), (0, 0, 0), False, 34.0),
        (4, "04_plague_of_shadows", V2_DIR / "orig_04_plague_of_shadows.jpeg", (268, 124), (34, 18, 59), False, 38.0),
        (7, "07_specter_of_torment", V2_DIR / "orig_07_specter_of_torment.jpeg", (268, 124), (0, 0, 0), False, 42.0),
        (11, "11_king_of_cards", V2_DIR / "orig_11_king_of_cards.jpeg", (268, 124), (0, 0, 0), False, 42.0),
    ]

    meta_path = TS_DIR / "metadata.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    frs_meta = [n for n in meta["Node"]["children"][0]["children"] if n["type"] == 10]
    seqs = [n for n in meta["Node"]["children"][0]["children"] if n["type"] == 12]
    frame_to_hash = {}
    for s in seqs:
        h = str(s["body"]["hash_name"])
        for c in s["children"]:
            if c["type"] == 11:
                frame_to_hash.setdefault(c["body"]["frame"], h)

    sheet_imgs = []
    for fi, slug, src, (tw, th), outline_col, mag_mode, bg_tol in jobs:
        orig_im = wflz.reassemble_frame(frs_orig[fi])
        pal = extract_palette(orig_im)
        fg = remove_bg_floodfill(src, bg_tol=bg_tol, magenta_mode=mag_mode)
        loc_im = downsample_and_quantize(fg, tw, th, pal, outline_color=outline_col, magenta_mode=mag_mode)
        save_compare(orig_im, loc_im, OUT_DIR / f"compare_v2_{slug}.png", scale=3)
        sheet_imgs.append(loc_im)
        print(f"f{fi:2d} {slug:22s}: fg={fg.size} -> {loc_im.size}, orig_pal={len(pal)}")

        if args.apply:
            fp = TS_DIR / frame_to_hash[fi] / f"frame_{fi}.png"
            loc_im.save(fp)
            vb = [c for c in frs_meta[fi]["children"] if c["type"] == 2][0]["body"]
            nv = vb["num_verts"]
            pieces = [{"posX": -134.0, "posY": -104.0, "texX": 0, "texY": 0, "width": tw, "height": th}]
            for _ in range(nv - 1):
                pieces.append({"posX": 0.0, "posY": 0.0, "texX": 0, "texY": 0, "width": 1, "height": 1})
            vb["pieces"] = pieces

    if args.apply:
        meta_path.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")

    # Combined sheet of all 6 V2 logos (skipping base f0 duplicate? keep f13, f9, f4, f7, f11 + f0)
    scale = 2
    cw, ch = 284 * scale, 136 * scale
    sheet = Image.new("RGBA", (cw * 2, ch * 3), (24, 24, 96, 255))
    for i, im in enumerate(sheet_imgs):
        col, row = i % 2, i // 2
        sc = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        sheet.alpha_composite(sc, (col * cw + (cw - sc.width) // 2, row * ch + (ch - sc.height) // 2))
    sheet.save(OUT_DIR / "all_6_v2_preview.png")

    # Battle Showdown (СУТИЧКА)
    mb_orig = wflz.load_anb(ORIG_BATTLE_ANB)
    fb_orig = wflz.reassemble_frame(wflz.get_nodes(10, mb_orig["Node"], [])[3])
    pal_b = extract_palette(fb_orig)
    battle_src = V2_DIR / "orig_battle_showdown_sutychka.jpg"
    if not battle_src.exists():
        battle_src = V2_DIR / "orig_battle_showdown.jpeg"
    fg_b = remove_bg_floodfill(battle_src, bg_tol=42.0, magenta_mode=False)
    loc_b = downsample_and_quantize(fg_b, 288, 152, pal_b, outline_color=(0, 0, 0), magenta_mode=False)
    save_compare(fb_orig, loc_b, OUT_DIR / "compare_v2_battle_showdown.png", scale=2)
    print(f"Battle showdown         : fg={fg_b.size} -> {loc_b.size}, orig_pal={len(pal_b)}")

    if args.apply and not args.skip_battle:
        f3 = wflz.get_nodes(10, mb_orig["Node"], [])[3]
        wflz.set_frame_image(f3, loc_b, pos_origin=(-142.0, -118.0), update_bounds=True)
        wflz.save_anb(mb_orig, LOC_BATTLE_ANB)
        print(f"Saved patched {LOC_BATTLE_ANB}")

    print(f"Saved all V2 previews to {OUT_DIR}")


if __name__ == "__main__":
    main()
