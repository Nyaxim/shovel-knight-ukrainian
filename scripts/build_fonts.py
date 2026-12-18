#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Patch pressStart_8 (Ґ/ґ + toUpper aliases) and 04b_03_10 (Cyrillic from pixelCyr_7) for Ukrainian."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from PIL import Image, ImageDraw

# 7px wide: 6px bar + 3px crisp upturned hook extending 1px past the bar
GLYPH_GHE_UPTURN_SAFE = [
    "....###",
    "######.",
    "##.....",
    "##.....",
    "##.....",
    "##.....",
    "##.....",
]

GLYPH_GHE_UPTURN_TALL = [
    "....###",
    "######.",
    "##.....",
    "##.....",
    "##.....",
    "##.....",
    "##.....",
    "##.....",
]

GLYPH_ghe_upturn = [
    "....###",
    "######.",
    "##.....",
    "##.....",
    "##.....",
    "##.....",
]

# ShovelKnight.exe toUpper() bug maps U+0404/0406/0407 (0x03F8..0x040F) via cp - 0x20:
TOUPPER_ALIAS_MAP = {
    996: 1028,  # U+03E4 <- U+0404 (Є)
    998: 1030,  # U+03E6 <- U+0406 (І)
    999: 1031,  # U+03E7 <- U+0407 (Ї)
}

WHITE = (255, 255, 255, 255)
TRANSPARENT = (0, 0, 0, 0)


def parse_char_line(line: str) -> dict[str, int]:
    return {m.group(1): int(m.group(2)) for m in re.finditer(r"(\w+)=([^\s]+)", line)}


def format_char_line(d: dict[str, int]) -> str:
    return (
        f"char id={d['id']:<4d} x={d['x']:<5d} y={d['y']:<5d} width={d['width']:<5d} "
        f"height={d['height']:<5d} xoffset={d['xoffset']:<5d} yoffset={d['yoffset']:<5d} "
        f"xadvance={d['xadvance']:<5d} page={d.get('page', 0):<2d} chnl={d.get('chnl', 15)}"
    )


def bboxes_overlap(a: tuple[int, int, int, int], b: tuple[int, int, int, int]) -> bool:
    ax1, ay1, aw, ah = a
    bx1, by1, bw, bh = b
    if aw <= 0 or ah <= 0 or bw <= 0 or bh <= 0:
        return False
    return not (ax1 + aw <= bx1 or bx1 + bw <= ax1 or ay1 + ah <= by1 or by1 + bh <= ay1)


def draw_bitmap(img: Image.Image, x0: int, y0: int, rows: list[str]) -> None:
    """Stamp an ASCII bitmap onto RGBA image strictly inside free transparent pixels."""
    h = len(rows)
    w = len(rows[0])
    for yy in range(h):
        for xx in range(w):
            px = x0 + xx
            py = y0 + yy
            if img.getpixel((px, py))[3] != 0:
                raise RuntimeError(f"Target pixel ({px}, {py}) is not transparent!")
            img.putpixel((px, py), WHITE if rows[yy][xx] == "#" else TRANSPARENT)


def inject_fnt_records(lines: list[str], extra_lines: list[str], total_count: int) -> list[str]:
    out_lines: list[str] = []
    inserted = False
    for line in lines:
        if line.startswith("chars count="):
            out_lines.append(f"chars count={total_count}")
        elif line.startswith("kernings ") and not inserted:
            out_lines.extend(extra_lines)
            inserted = True
            out_lines.append(line)
        else:
            out_lines.append(line)
    if not inserted:
        out_lines.extend(extra_lines)
    return out_lines


def build_press_start_ukr(
    in_dir: str | Path,
    out_dir: str | Path,
    variant: str = "tall",
    preview_path: str | Path | None = None,
) -> tuple[Path, Path]:
    """Create patched pressStart_8.fnt (with Ґ/ґ + toUpper aliases) and pressStart_8_0.png."""
    if variant not in ("safe", "tall"):
        raise ValueError(f"Unsupported variant: {variant}")

    in_path = Path(in_dir)
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    fnt_in = in_path / "pressStart_8.fnt"
    png_in = in_path / "pressStart_8_0.png"

    lines = fnt_in.read_text(encoding="utf-8").splitlines()
    existing_chars = [parse_char_line(line) for line in lines if line.startswith("char ")]
    cmap = {c["id"]: c for c in existing_chars}

    for cid in (1168, 1169, *TOUPPER_ALIAS_MAP.keys()):
        if cid in cmap:
            raise RuntimeError(f"pressStart_8.fnt already contains id={cid}")

    upper_bmp = GLYPH_GHE_UPTURN_SAFE if variant == "safe" else GLYPH_GHE_UPTURN_TALL
    upper_yo = 0 if variant == "safe" else -1
    lower_bmp = GLYPH_ghe_upturn
    lower_yo = 1

    placements = [
        {"id": 1168, "x": 0, "y": 184, "width": 7, "height": len(upper_bmp), "xoffset": 1, "yoffset": upper_yo, "xadvance": 8, "bmp": upper_bmp},
        {"id": 1169, "x": 8, "y": 184, "width": 7, "height": len(lower_bmp), "xoffset": 1, "yoffset": lower_yo, "xadvance": 8, "bmp": lower_bmp},
    ]

    img = Image.open(png_in).convert("RGBA")
    for p in placements:
        if p["y"] < 184:
            raise RuntimeError("Glyph placement must stay at y >= 184")
        box = (p["x"], p["y"], p["width"], p["height"])
        for ec in existing_chars:
            ebox = (ec["x"], ec["y"], ec["width"], ec["height"])
            if bboxes_overlap(box, ebox):
                raise RuntimeError(f"Overlap between new char {p['id']} and existing char {ec['id']}")
        draw_bitmap(img, p["x"], p["y"], p["bmp"])

    png_out = out_path / "pressStart_8_0.png"
    img.save(png_out, format="PNG")

    extra_records: list[dict[str, int]] = [
        {k: p[k] for k in ("id", "x", "y", "width", "height", "xoffset", "yoffset", "xadvance")}
        for p in placements
    ]
    for alias_id, target_id in TOUPPER_ALIAS_MAP.items():
        base = dict(cmap[target_id])
        base["id"] = alias_id
        extra_records.append(base)

    extra_lines = [format_char_line(r) for r in extra_records]
    total_chars = len(existing_chars) + len(extra_lines)
    out_lines = inject_fnt_records(lines, extra_lines, total_chars)

    fnt_out = out_path / "pressStart_8.fnt"
    fnt_out.write_text("\r\n".join(out_lines) + "\r\n", encoding="utf-8", newline="")

    if preview_path is not None:
        generate_preview(png_in, existing_chars, Path(preview_path))

    return fnt_out, png_out


def build_small_fonts_for_deu(in_dir: str | Path, out_dir: str | Path) -> None:
    """Copy Cyrillic/Ukrainian glyphs from pixelCyr_7 into 04b_03_10 and add toUpper aliases to both.

    In German (slot deu), ShovelKnight.exe does NOT swap 04b_03_10.fnt for pixelCyr_7.fnt,
    so small UI screens (SaveData, Inventory, Alchemy, Cards, SoundTest) use 04b_03_10.fnt.
    """
    in_path = Path(in_dir)
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    # 1. Patch pixelCyr_7.fnt with toUpper aliases (996, 998, 999)
    px_lines = (in_path / "pixelCyr_7.fnt").read_text(encoding="utf-8").splitlines()
    px_chars = [parse_char_line(l) for l in px_lines if l.startswith("char ")]
    px_map = {c["id"]: c for c in px_chars}
    px_aliases = []
    for alias_id, target_id in TOUPPER_ALIAS_MAP.items():
        if alias_id not in px_map:
            rec = dict(px_map[target_id])
            rec["id"] = alias_id
            px_aliases.append(format_char_line(rec))
    px_out_lines = inject_fnt_records(px_lines, px_aliases, len(px_chars) + len(px_aliases))
    (out_path / "pixelCyr_7.fnt").write_text("\r\n".join(px_out_lines) + "\r\n", encoding="utf-8", newline="")

    # 2. Copy missing Cyrillic + Ukrainian + punctuation glyphs from pixelCyr_7 into 04b_03_10
    b_lines = (in_path / "04b_03_10.fnt").read_text(encoding="utf-8").splitlines()
    b_chars = [parse_char_line(l) for l in b_lines if l.startswith("char ")]
    b_ids = {c["id"] for c in b_chars}

    px_img = Image.open(in_path / "pixelCyr_7_0.png").convert("RGBA")
    b_img = Image.open(in_path / "04b_03_10_0.png").convert("RGBA")

    max_b_y = max(c["y"] + c["height"] for c in b_chars)
    start_y = max(20, max_b_y + 4)  # 04b_03_10 uses y=0..15; start at y=20

    # Copy all glyphs from pixelCyr_7 that are absent in 04b_03_10 (Cyrillic + typographic punctuation)
    new_records: list[dict[str, int]] = []
    new_map: dict[int, dict[str, int]] = {}
    for pc in px_chars:
        cid = pc["id"]
        if cid in b_ids:
            continue
        dst_x = pc["x"]
        dst_y = start_y + pc["y"]
        w, h = pc["width"], pc["height"]
        if w > 0 and h > 0:
            if dst_x + w > b_img.width or dst_y + h > b_img.height:
                raise RuntimeError(f"04b_03_10 atlas overflow for id={cid}")
            crop = px_img.crop((pc["x"], pc["y"], pc["x"] + w, pc["y"] + h))
            # Verify destination area is empty
            for yy in range(h):
                for xx in range(w):
                    if b_img.getpixel((dst_x + xx, dst_y + yy))[3] != 0:
                        raise RuntimeError(f"04b_03_10 target pixel ({dst_x+xx},{dst_y+yy}) not empty")
            b_img.paste(crop, (dst_x, dst_y))
        rec = dict(pc)
        rec["x"] = dst_x
        rec["y"] = dst_y
        # Align pixelCyr_7 (base=7) to 04b_03_10 (base=6)
        rec["yoffset"] = pc["yoffset"] - 1
        new_records.append(rec)
        new_map[cid] = rec

    # Also add toUpper aliases (996, 998, 999) into 04b_03_10.fnt
    for alias_id, target_id in TOUPPER_ALIAS_MAP.items():
        if alias_id not in b_ids:
            rec = dict(new_map[target_id])
            rec["id"] = alias_id
            new_records.append(rec)

    b_img.save(out_path / "04b_03_10_0.png", format="PNG")
    extra_b_lines = [format_char_line(r) for r in new_records]
    b_out_lines = inject_fnt_records(b_lines, extra_b_lines, len(b_chars) + len(extra_b_lines))
    (out_path / "04b_03_10.fnt").write_text("\r\n".join(b_out_lines) + "\r\n", encoding="utf-8", newline="")


def render_text_bitmap(
    img: Image.Image,
    cmap: dict[int, dict[str, int]],
    text: str,
    override_glyphs: dict[int, tuple[list[str], int, int, int]] | None = None,
) -> Image.Image:
    """Render text at 1x resolution using exact BMFont xoffset/yoffset/xadvance."""
    width = sum((override_glyphs[ord(ch)][3] if override_glyphs and ord(ch) in override_glyphs else cmap[ord(ch)]["xadvance"]) for ch in text) + 4
    height = 12
    canvas = Image.new("RGBA", (width, height), TRANSPARENT)
    pen_x = 2
    base_top = 2
    for ch in text:
        cp = ord(ch)
        if override_glyphs and cp in override_glyphs:
            bmp, xo, yo, xa = override_glyphs[cp]
            for yy, row in enumerate(bmp):
                for xx, px in enumerate(row):
                    if px == "#":
                        canvas.putpixel((pen_x + xo + xx, base_top + yo + yy), WHITE)
            pen_x += xa
        else:
            g = cmap[cp]
            if g["width"] > 0 and g["height"] > 0:
                crop = img.crop((g["x"], g["y"], g["x"] + g["width"], g["y"] + g["height"]))
                canvas.alpha_composite(crop, (pen_x + g["xoffset"], base_top + g["yoffset"]))
            pen_x += g["xadvance"]
    return canvas


def generate_preview(orig_png: Path, existing_chars: list[dict[str, int]], preview_path: Path) -> None:
    """Generate an 8x nearest-neighbor visual comparison sheet."""
    img = Image.open(orig_png).convert("RGBA")
    cmap = {c["id"]: c for c in existing_chars}

    w1x, h1x = 368, 72
    sheet = Image.new("RGBA", (w1x, h1x), (24, 24, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.rectangle((0, 36, w1x - 1, h1x - 1), fill=(44, 53, 77, 255))

    glyph_seq = [
        ("Г", None),
        ("Ґ_safe", (GLYPH_GHE_UPTURN_SAFE, 1, 0, 8)),
        ("Ґ_tall", (GLYPH_GHE_UPTURN_TALL, 1, -1, 8)),
        ("г", None),
        ("ґ", (GLYPH_ghe_upturn, 1, 1, 8)),
        ("І", None),
        ("і", None),
        ("Ї", None),
        ("ї", None),
        ("Є", None),
        ("є", None),
    ]
    x_cur = 6
    for label, ovr in glyph_seq:
        draw.rectangle((x_cur, 4, x_cur + 7, 13), outline=(70, 78, 105, 255))
        if ovr is not None:
            bmp, xo, yo, _xa = ovr
            for yy, row in enumerate(bmp):
                for xx, px in enumerate(row):
                    if px == "#":
                        sheet.putpixel((x_cur + xo + xx, 5 + yo + yy), WHITE)
        else:
            g = cmap[ord(label)]
            crop = img.crop((g["x"], g["y"], g["x"] + g["width"], g["y"] + g["height"]))
            sheet.alpha_composite(crop, (x_cur + g["xoffset"], 5 + g["yoffset"]))
        x_cur += 14

    sample = "ГРАТИ Ґґ Її Єє Іі Ґудзик ґанок ’ … ©"
    ovr_safe = {1168: (GLYPH_GHE_UPTURN_SAFE, 1, 0, 8), 1169: (GLYPH_ghe_upturn, 1, 1, 8)}
    ovr_tall = {1168: (GLYPH_GHE_UPTURN_TALL, 1, -1, 8), 1169: (GLYPH_ghe_upturn, 1, 1, 8)}

    line_safe = render_text_bitmap(img, cmap, sample, ovr_safe)
    line_tall = render_text_bitmap(img, cmap, sample, ovr_tall)

    sheet.alpha_composite(line_safe, (4, 20))
    sheet.alpha_composite(line_safe, (4, 40))
    sheet.alpha_composite(line_tall, (4, 55))

    preview_path.parent.mkdir(parents=True, exist_ok=True)
    scaled = sheet.resize((w1x * 8, h1x * 8), Image.Resampling.NEAREST)
    scaled.save(preview_path, format="PNG")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Patch pressStart_8 and 04b_03_10 fonts for Ukrainian.")
    parser.add_argument("--in-dir", default="work/unpacked/global_vram/fonts", help="Source unpacked fonts dir")
    parser.add_argument("--out-dir", default="work/smoke_build/global_vram/fonts", help="Output fonts dir")
    parser.add_argument("--variant", choices=("safe", "tall"), default="tall", help="Uppercase Ґ variant")
    parser.add_argument("--preview", default="work/preview/pressStart_8_preview.png", help="Preview PNG path (or empty)")
    args = parser.parse_args(argv)

    preview = args.preview if args.preview else None
    fnt_out, png_out = build_press_start_ukr(args.in_dir, args.out_dir, variant=args.variant, preview_path=preview)
    build_small_fonts_for_deu(args.in_dir, args.out_dir)
    print(f"Built pressStart_8 ({args.variant}): {fnt_out}, {png_out}")
    print(f"Built 04b_03_10 + pixelCyr_7 aliases in: {args.out_dir}")
    if preview:
        print(f"Preview saved: {preview}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
