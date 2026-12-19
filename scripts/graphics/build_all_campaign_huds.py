#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate WayForward-style 5px pixel-art Ukrainian HUD labels for all campaign HUD_border_*.anb."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_hud_deu import DASH_WIDE, GLYPHS as BASE_GLYPHS  # noqa: E402

GLYPHS = dict(BASE_GLYPHS)
GLYPHS.update(
    {
        "А": [
            ".###.",
            "#...#",
            "#####",
            "#...#",
            "#...#",
        ],
        "В": [
            "####.",
            "#...#",
            "####.",
            "#...#",
            "####.",
        ],
        "Г": [
            "#####",
            "#....",
            "#....",
            "#....",
            "#....",
        ],
        "К": [
            "#...#",
            "#..#.",
            "###..",
            "#..#.",
            "#...#",
        ],
        "М": [
            "#...#",
            "##.##",
            "#.#.#",
            "#...#",
            "#...#",
        ],
        "Н": [
            "#...#",
            "#...#",
            "#####",
            "#...#",
            "#...#",
        ],
        "П": [
            "#####",
            "#...#",
            "#...#",
            "#...#",
            "#...#",
        ],
        "С": [
            ".####",
            "#....",
            "#....",
            "#....",
            ".####",
        ],
        "/": [
            "..#",
            "..#",
            ".#.",
            "#..",
            "#..",
        ],
        ".": [
            "...",
            "...",
            "...",
            "...",
            ".#.",
        ],
    }
)


def render_word(word: str, *, wide_dash: bool = False, gap: int = 1) -> Image.Image:
    rows = [DASH_WIDE if (ch == "-" and wide_dash) else GLYPHS[ch] for ch in word]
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


TARGETS = [
    {
        "name": "HUD_border_plague",
        "frame_idx": 4,
        "hash_dir": "3203093894",
        "size": (56, 24),
        "num_verts": 3,
        "hash_size": 48,
        "specs": [
            ("-ЕНЕРГІЯ-", 1, 1, -124.0, -7.0, False),  # wait: 9 chars -> measure! Fallback below if >55
            ("-ЖИТТЯ-", 1, 8, -38.0, -7.0, False),
            ("-БОС-", 1, 15, 150.0, -7.0, True),
        ],
    },
    {
        "name": "HUD_border_specter",
        "frame_idx": 4,
        "hash_dir": "3203093894",
        "size": (68, 24),
        "num_verts": 3,
        "hash_size": 48,
        "specs": [
            ("-ТЕМРЯВА-", 1, 1, -115.0, -7.0, False),
            ("-ВОЛЯ-", 1, 9, -42.0, -7.0, False),
            ("-БОС-", 1, 16, 158.0, -7.0, True),
        ],
    },
    {
        "name": "HUD_border_specterNGPlus",
        "frame_idx": 4,
        "hash_dir": "3203093894",
        "size": (52, 28),
        "num_verts": 4,
        "hash_size": 64,
        "specs": [
            ("-ТЕМР/", 1, 1, -115.0, -7.0, False),
            ("ВОЛЯ-", 1, 8, -83.0, -7.0, False),
            ("-БОС-", 1, 15, 158.0, -7.0, True),
        ],
        "dummy": True,
    },
    {
        "name": "HUD_border_king",
        "frame_idx": 2,
        "hash_dir": "3203093894",
        "size": (56, 24),
        "num_verts": 3,
        "hash_size": 48,
        "specs": [
            ("-ЖИТТЯ-", 1, 1, -38.0, -7.0, False),
            ("-СНАГА-", 1, 8, -124.0, -7.0, False),
            ("-БОС-", 1, 15, 158.0, -7.0, True),
        ],
    },
    {
        "name": "HUD_border_kingNGPlus",
        "frame_idx": 2,
        "hash_dir": "3203093894",
        "size": (64, 16),
        "num_verts": 2,
        "hash_size": 32,
        "specs": [
            ("-СКАРБИ-", 1, 1, -83.0, -7.0, False),
            ("-БОС-", 1, 8, 158.0, -7.0, True),
        ],
    },
]


def main() -> None:
    root = Path("work/preview/hud_all")
    sheet = Image.new("RGBA", (80 * 5, 36), (0, 0, 0, 255))

    for col_i, cfg in enumerate(TARGETS):
        name = cfg["name"]
        cw, ch = cfg["size"]
        d = root / name
        out_png = d / cfg["hash_dir"] / f"frame_{cfg['frame_idx']}.png"
        meta_path = d / "metadata.json"

        canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        pieces = []
        print(f"=== {name} ({cw}x{ch}) ===")
        for word, tx, ty, px_pos, py_pos, wide in cfg["specs"]:
            spr = render_word(word, wide_dash=wide, gap=1)
            w, h = spr.size
            assert tx + w <= cw and ty + h <= ch, f"{name}: {word} ({w}x{h}) exceeds {cw}x{ch} at ({tx},{ty})!"
            canvas.paste(spr, (tx, ty), spr)
            pieces.append({"posX": px_pos, "posY": py_pos, "texX": tx, "texY": ty, "width": w, "height": h})
            print(f"  {word:12s}: {w}x{h} at tex=({tx},{ty}) pos=({px_pos},{py_pos})")

        if cfg.get("dummy"):
            pieces.append({"posX": 0.0, "posY": 0.0, "texX": 0, "texY": ch - 1, "width": 1, "height": 1})

        assert len(pieces) == cfg["num_verts"]
        canvas.save(out_png)
        sheet.alpha_composite(canvas, (col_i * 80, 0))

        # Update metadata.json preserving exact width, height, num_verts, hash_size
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        frs = [n for n in meta["Node"]["children"][0]["children"] if n["type"] == 10]
        f_node = frs[cfg["frame_idx"]]
        v_node = [c for c in f_node["children"] if c["type"] == 2][0]
        assert v_node["body"]["num_verts"] == cfg["num_verts"]
        assert v_node["body"]["hash_size"] == cfg["hash_size"]
        v_node["body"]["pieces"] = pieces
        meta_path.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")

    sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(root / "all_campaigns_hud_preview.png")
    print(f"\nSaved preview: {root / 'all_campaigns_hud_preview.png'}")


if __name__ == "__main__":
    main()
