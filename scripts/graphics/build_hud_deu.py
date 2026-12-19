#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate WayForward-style 5px pixel-art Ukrainian HUD labels for HUD_border.anb (frame_3 / German)."""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

# Exact 5px-tall rounded HUD font matching Shovel Knight HUD_border.anb (frame_1..8)
# Compact 5px-wide glyphs so -ЗОЛОТО- and -ЖИТТЯ- fit cleanly inside 52x36 texture
GLYPHS: dict[str, list[str]] = {
    "-": [
        "...",
        "...",
        "###",
        "...",
        "...",
    ],
    "Б": [
        "#####",
        "#....",
        "####.",
        "#...#",
        "####.",
    ],
    "Е": [
        "#####",
        "#....",
        "####.",
        "#....",
        "#####",
    ],
    "Ж": [
        "#.#.#",
        ".#.#.",
        ".###.",
        ".#.#.",
        "#.#.#",
    ],
    "З": [
        "####.",
        "....#",
        ".###.",
        "....#",
        "####.",
    ],
    "И": [
        "#...#",
        "#..##",
        "#.#.#",
        "##..#",
        "#...#",
    ],
    "І": [
        "###",
        ".#.",
        ".#.",
        ".#.",
        "###",
    ],
    "Л": [
        "..###",
        ".#..#",
        ".#..#",
        ".#..#",
        "#...#",
    ],
    "О": [
        ".###.",
        "#...#",
        "#...#",
        "#...#",
        ".###.",
    ],
    "Р": [
        "####.",
        "#...#",
        "####.",
        "#....",
        "#....",
    ],
    "С": [
        ".####",
        "#....",
        "#....",
        "#....",
        ".####",
    ],
    "Т": [
        "#####",
        "..#..",
        "..#..",
        "..#..",
        "..#..",
    ],
    "Ч": [
        "#...#",
        "#...#",
        ".####",
        "....#",
        "....#",
    ],
    "Я": [
        ".####",
        "#...#",
        ".####",
        ".#..#",
        "#...#",
    ],
}

# Wider dash for shorter labels so visual balance matches original HUD
DASH_WIDE = [
    ".....",
    ".....",
    "#####",
    ".....",
    ".....",
]


def render_word(word: str, *, wide_dash: bool = False, gap: int = 1) -> Image.Image:
    rows: list[list[str]] = []
    for ch in word:
        rows.append(DASH_WIDE if (ch == "-" and wide_dash) else GLYPHS[ch])
    total_w = sum(len(g[0]) for g in rows) + gap * (len(rows) - 1)
    im = Image.new("RGBA", (total_w, 5), (0, 0, 0, 0))
    px = im.load()
    cx = 0
    for g in rows:
        gw = len(g[0])
        for y, line in enumerate(g):
            for x, ch in enumerate(line):
                if ch == "#":
                    px[cx + x, y] = (255, 255, 255, 255)
        cx += gw + gap
    return im


def main() -> None:
    hud_dir = Path("work/preview/hud_check/HUD_border")
    out_png = hud_dir / "3203093894/frame_3.png"
    meta_path = hud_dir / "metadata.json"

    canvas = Image.new("RGBA", (52, 36), (0, 0, 0, 0))

    # Label specs: (word, texX, texY, posX, posY, wide_dash)
    specs = [
        ("-РЕЧІ-", 1, 1, -113.0, -7.0, True),
        ("-ЗОЛОТО-", 1, 8, -193.0, -7.0, False),
        ("-БОС-", 1, 15, 158.0, -7.0, True),
        ("-ЖИТТЯ-", 1, 22, -39.0, -7.0, False),
    ]

    pieces = []
    for word, tx, ty, px_pos, py_pos, wide in specs:
        spr = render_word(word, wide_dash=wide, gap=1)
        w, h = spr.size
        assert tx + w <= 52 and ty + h <= 36, f"{word} ({w}x{h}) exceeds 52x36 at ({tx},{ty})!"
        canvas.paste(spr, (tx, ty), spr)
        pieces.append({"posX": px_pos, "posY": py_pos, "texX": tx, "texY": ty, "width": w, "height": h})
        print(f"  {word:10s}: {w}x{h} at tex=({tx},{ty}) pos=({px_pos},{py_pos})")

    # Keep exact num_verts=5, hash_size=80 by placing a 1x1 transparent dummy piece
    pieces.append({"posX": 0.0, "posY": 0.0, "texX": 0, "texY": 35, "width": 1, "height": 1})

    canvas.save(out_png)

    # Save zoomed preview on black background for easy visual check
    preview = Image.new("RGBA", (52, 36), (0, 0, 0, 255))
    preview.alpha_composite(canvas)
    preview.resize((52 * 8, 36 * 8), Image.NEAREST).save("work/preview/hud_check/hud_ukr_preview.png")

    # Save simulated top bar preview (404x20) overlaid on frame_0
    bar_bg = Image.open(hud_dir / "2594772084/frame_0.png").convert("RGBA")
    bar = Image.new("RGBA", (404, 20), (0, 0, 0, 255))
    bar.alpha_composite(bar_bg)
    for pc in pieces[:4]:
        crop = canvas.crop((pc["texX"], pc["texY"], pc["texX"] + pc["width"], pc["texY"] + pc["height"]))
        screen_x = int(pc["posX"] + 202)
        screen_y = int(pc["posY"] + 8)
        if 0 <= screen_x < 404:
            bar.alpha_composite(crop, (screen_x, max(0, screen_y)))
    bar.resize((404 * 3, 20 * 3), Image.NEAREST).save("work/preview/hud_check/hud_bar_preview.png")

    # Update frame_3 pieces inside metadata.json (preserving num_verts=5, hash_size=80, width=52, height=36)
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    frs = [n for n in meta["Node"]["children"][0]["children"] if n["type"] == 10]
    f3 = frs[3]
    v_node = [c for c in f3["children"] if c["type"] == 2][0]
    assert v_node["body"]["num_verts"] == 5 and v_node["body"]["hash_size"] == 80
    v_node["body"]["pieces"] = pieces
    meta_path.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    print(f"Updated {out_png} and {meta_path}")


if __name__ == "__main__":
    main()
