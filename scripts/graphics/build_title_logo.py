#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chroma-key, downsample, and 7-color palette-quantize the Ukrainian ЛИЦАР ЛОПАТИ title logo into titleScreen.anb."""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

SRC_IMG = Path(
    r"C:\Users\nyaks\.gemini\antigravity-cli\brain\3e061550-6610-4418-b774-e53005e46c2a\lytsar_lopaty_logo_1797629133649.jpg"
)

# Exact 7-color palette extracted from original titleScreen frame_0 (SHOVEL KNIGHT)
PALETTE = [
    (0, 0, 0),
    (140, 24, 0),
    (172, 16, 0),
    (228, 96, 24),
    (252, 160, 72),
    (252, 224, 180),
    (252, 248, 252),
]

TARGET_W, TARGET_H = 268, 100


def is_magenta(r: int, g: int, b: int) -> bool:
    # Magenta chroma-key test (generous for JPEG compression artifacts)
    return (r > 150 and b > 150 and g < 110) or (min(r, b) - g > 90)


def nearest_palette(r: int, g: int, b: int) -> tuple[int, int, int]:
    best = PALETTE[0]
    best_d = 10**9
    for pr, pg, pb in PALETTE:
        # Weighted perceptual distance slightly favoring luminance
        dr, dg, db = r - pr, g - pg, b - pb
        d = 3 * dr * dr + 4 * dg * dg + 2 * db * db
        if d < best_d:
            best_d = d
            best = (pr, pg, pb)
    return best


def main() -> None:
    src = Image.open(SRC_IMG).convert("RGBA")
    sw, sh = src.size
    sp = src.load()

    # 1. Chroma-key magenta background -> alpha=0
    min_x, min_y, max_x, max_y = sw, sh, 0, 0
    for y in range(sh):
        for x in range(sw):
            r, g, b, _ = sp[x, y]
            if is_magenta(r, g, b):
                sp[x, y] = (0, 0, 0, 0)
            else:
                # Despill faint magenta fringe on black outline pixels
                if b > r + 25 and b > g + 25:
                    sp[x, y] = (0, 0, 0, 255)
                if x < min_x:
                    min_x = x
                if x > max_x:
                    max_x = x
                if y < min_y:
                    min_y = y
                if y > max_y:
                    max_y = y

    crop = src.crop((min_x, min_y, max_x + 1, max_y + 1))
    cw, ch = crop.size
    print(f"Cropped logo: {cw}x{ch} from {sw}x{sh}")

    # 2. Scale proportionally to fit inside 264x96 (leaving 2px safety margin inside 268x100)
    scale = min((TARGET_W - 4) / cw, (TARGET_H - 4) / ch)
    nw, nh = max(1, round(cw * scale)), max(1, round(ch * scale))
    # Resize using BOX for crisp downsampling of pixel-art grid, then binarize alpha
    small = crop.resize((nw, nh), Image.BOX)
    smp = small.load()

    # 3. Quantize to exact 7 Shovel Knight colors on transparent 268x100 canvas
    out = Image.new("RGBA", (TARGET_W, TARGET_H), (0, 0, 0, 0))
    op = out.load()
    ox = (TARGET_W - nw) // 2
    oy = (TARGET_H - nh) // 2

    for y in range(nh):
        for x in range(nw):
            r, g, b, a = smp[x, y]
            if a < 140:
                continue
            pr, pg, pb = nearest_palette(r, g, b)
            op[ox + x, oy + y] = (pr, pg, pb, 255)

    # 4. Crisp 1px black outline pass around non-transparent pixels that aren't already outlined
    #    (helps preserve razor-sharp retro edges after downsampling)
    base = out.copy()
    bp = base.load()
    for y in range(1, TARGET_H - 1):
        for x in range(1, TARGET_W - 1):
            if bp[x, y][3] == 0:
                # Only add black pixel where it sits next to bright gold/cream/orange (not black)
                neighbors = (bp[x - 1, y], bp[x + 1, y], bp[x, y - 1], bp[x, y + 1])
                if any(n[3] > 0 and n[:3] != (0, 0, 0) for n in neighbors):
                    op[x, y] = (0, 0, 0, 255)

    # Ensure strictly 7 opaque colors + transparent
    uniq = {p for p in out.getdata() if p[3] > 0}
    print(f"Final logo placed: {nw}x{nh} at ({ox},{oy}) on {TARGET_W}x{TARGET_H}; unique colors={len(uniq)}")

    # 5. Save atlas PNG + update titleScreen/metadata.json
    ts_dir = Path("work/preview/hud_all/titleScreen")
    frame_png = ts_dir / "1313162854/frame_0.png"
    meta_path = ts_dir / "metadata.json"
    out.save(frame_png)

    # Update frame_0 pieces: piece 0 covers full 268x100 at (-134, -104), rest are 1x1 transparent dummies
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    frs = [n for n in meta["Node"]["children"][0]["children"] if n["type"] == 10]
    v_node = [c for c in frs[0]["children"] if c["type"] == 2][0]
    assert v_node["body"]["num_verts"] == 12 and v_node["body"]["hash_size"] == 192
    pieces = [{"posX": -134.0, "posY": -104.0, "texX": 0, "texY": 0, "width": TARGET_W, "height": TARGET_H}]
    for _ in range(11):
        pieces.append({"posX": 0.0, "posY": 0.0, "texX": 0, "texY": 0, "width": 1, "height": 1})
    v_node["body"]["pieces"] = pieces
    meta_path.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")

    # 6. Save preview on Shovel Knight night-sky blue background (3x zoom)
    bg = Image.new("RGBA", (TARGET_W + 24, TARGET_H + 24), (24, 24, 96, 255))
    bg.alpha_composite(out, (12, 12))
    preview_path = Path("work/preview/hud_all/lytsar_lopaty_preview.png")
    bg.resize((bg.width * 3, bg.height * 3), Image.NEAREST).save(preview_path)
    print(f"Saved: {frame_png}, {preview_path}")


if __name__ == "__main__":
    main()
