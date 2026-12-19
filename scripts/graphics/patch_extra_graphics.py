#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Patch remaining unlocalized Ukrainian graphics (coop HUD, Game Over, The End) using pure-Python WFLZ."""

from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

GRAPHICS_DIR = Path(__file__).resolve().parent
ROOT = GRAPHICS_DIR.parent.parent
SCRIPTS_DIR = ROOT / "scripts"
for _d in (SCRIPTS_DIR, GRAPHICS_DIR):
    if str(_d) not in sys.path:
        sys.path.insert(0, str(_d))

import wflz  # noqa: E402
from build_hud_deu import render_word  # noqa: E402

FONT_SCRIPT = r"C:\Windows\Fonts\MTCORSVA.TTF"
OUT_ANB_DIR = ROOT / "work" / "patched_anbs"
PREVIEW_DIR = ROOT / "work" / "preview" / "extra_patched"


def render_binary_text(
    text: str,
    font_size: int,
    *,
    max_w: int,
    max_h: int,
    alpha_thresh: int = 110,
    stroke_px: int = 0,
) -> Image.Image:
    """Render crisp 1-bit pure white Cyrillic script text fitting inside (max_w, max_h)."""
    fsize = font_size
    while fsize >= 16:
        fnt = ImageFont.truetype(FONT_SCRIPT, fsize)
        dummy = Image.new("L", (max_w * 3, max_h * 3), 0)
        d = ImageDraw.Draw(dummy)
        d.text((max_w // 2, max_h // 2), text, font=fnt, fill=255, stroke_width=stroke_px, stroke_fill=255)
        bbox = dummy.getbbox()
        if not bbox:
            raise RuntimeError(f"Empty glyph render for {text!r}")
        crop = dummy.crop(bbox)
        if crop.width <= max_w and crop.height <= max_h:
            out = Image.new("RGBA", crop.size, (0, 0, 0, 0))
            sp = crop.load()
            op = out.load()
            for y in range(crop.height):
                for x in range(crop.width):
                    if sp[x, y] >= alpha_thresh:
                        op[x, y] = (255, 255, 255, 255)
            return out.crop(out.getbbox())
        fsize -= 2
    raise RuntimeError(f"Could not fit {text!r} into {max_w}x{max_h}")


def center_on_canvas(sprite: Image.Image, w: int, h: int) -> Image.Image:
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ox = (w - sprite.width) // 2
    oy = (h - sprite.height) // 2
    canvas.alpha_composite(sprite, (ox, oy))
    return canvas


def pad_to_mult4(im: Image.Image) -> Image.Image:
    nw = wflz.align(im.width, 4)
    nh = wflz.align(im.height, 4)
    if (nw, nh) == im.size:
        return im
    out = Image.new("RGBA", (nw, nh), (0, 0, 0, 0))
    out.alpha_composite(im, (0, 0))
    return out


def patch_hud_coop() -> None:
    src = ROOT / "work/unpacked/global_free/HUD/HUD_border_coop.anb"
    m = wflz.load_anb(src)
    frs = wflz.get_nodes(10, m["Node"], [])
    f3 = frs[3]  # German (deu) slot, hash 3203093894

    canvas = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    boss_sp = render_word("-БОС-", wide_dash=True, gap=1)
    gold_sp = render_word("-ЗОЛОТО-", wide_dash=False, gap=1)
    assert boss_sp.width <= 46 and gold_sp.width <= 46

    canvas.paste(boss_sp, (1, 1), boss_sp)
    canvas.paste(gold_sp, (1, 8), gold_sp)

    pieces = [
        {"posX": 158.0, "posY": -7.0, "texX": 1, "texY": 1, "width": boss_sp.width, "height": boss_sp.height},
        {"posX": -193.0, "posY": -7.0, "texX": 1, "texY": 8, "width": gold_sp.width, "height": gold_sp.height},
    ]
    wflz.set_frame_image(f3, canvas, pieces=pieces, update_bounds=True)
    out = OUT_ANB_DIR / "global_free/HUD/HUD_border_coop.anb"
    wflz.save_anb(m, out)

    # Preview
    prev = Image.new("RGBA", (48, 16), (0, 0, 0, 255))
    prev.alpha_composite(canvas)
    prev.resize((48 * 8, 16 * 8), Image.NEAREST).save(PREVIEW_DIR / "HUD_border_coop_f3.png")
    print(f"Patched HUD_border_coop.anb -> boss={boss_sp.size}, gold={gold_sp.size}")


def patch_game_over(src_pak_dir: Path) -> None:
    src = src_pak_dir / "battle_gameover/menus/battleGameOver.anb"
    m = wflz.load_anb(src)
    frs = wflz.get_nodes(10, m["Node"], [])
    f0 = frs[0]

    # Original assembled size is 171x44 at pos (-102, -59), center x=-16.5, y=-37
    # Wait: use 220x52 centered at original center (-16.5, -37) so 'Кінець гри' breathes beautifully!
    sp = render_binary_text("Кінець гри", 48, max_w=212, max_h=44, alpha_thresh=105)
    canvas = pad_to_mult4(center_on_canvas(sp, sp.width + 2, sp.height + 2))
    pos_x = round(-16.5 - canvas.width / 2)
    pos_y = round(-37.0 - canvas.height / 2)
    wflz.set_frame_image(f0, canvas, pos_origin=(pos_x, pos_y), update_bounds=True)
    out = OUT_ANB_DIR / "battle_gameover/menus/battleGameOver.anb"
    wflz.save_anb(m, out)

    prev = Image.new("RGBA", (canvas.width + 24, canvas.height + 24), (16, 16, 40, 255))
    prev.alpha_composite(canvas, (12, 12))
    prev.resize((prev.width * 2, prev.height * 2), Image.NEAREST).save(PREVIEW_DIR / "battleGameOver.png")
    print(f"Patched battleGameOver.anb -> {canvas.size} at ({pos_x}, {pos_y})")


def build_the_end_reveal_frames(m: dict, sp: Image.Image, target_w: int, target_h: int, center_x: float, center_y: float) -> None:
    """Animate pure-white calligraphic word revealing smoothly left-to-right across frames 0..99."""
    frs = wflz.get_nodes(10, m["Node"], [])
    assert len(frs) == 100
    full = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    ox = (target_w - sp.width) // 2
    oy = (target_h - sp.height) // 2
    full.alpha_composite(sp, (ox, oy))
    full_w_start = ox
    full_w_end = ox + sp.width

    pos_x0 = round(center_x - target_w / 2)
    pos_y0 = round(center_y - target_h / 2)

    for fi in range(100):
        # Reveal from frame 0 to frame 90 (soft hold on full text for frames 90..99)
        t = min(1.0, (fi + 1) / 91.0)
        # Gentle ease-in-out curve
        t_eased = t * t * (3.0 - 2.0 * t)
        cut_x = max(full_w_start + 1, min(target_w, round(full_w_start + (full_w_end - full_w_start) * t_eased)))
        if fi >= 90:
            cut_x = full_w_end

        crop_w = wflz.align(max(4, cut_x - ox + 2), 4)
        frame_img = Image.new("RGBA", (crop_w, wflz.align(target_h, 4)), (0, 0, 0, 0))
        vis = full.crop((ox, 0, min(target_w, cut_x), target_h))
        frame_img.paste(vis, (0, 0))

        # Keep vertex count valid (set single piece + dummies matching original num_verts)
        vert = [c for c in frs[fi]["children"] if c["type"] == 2][0]["body"]
        n_verts = int(vert["num_verts"])
        px_i = float(pos_x0 + ox)
        py_i = float(pos_y0)
        pieces = [{"posX": px_i, "posY": py_i, "texX": 0, "texY": 0, "width": frame_img.width, "height": frame_img.height}]
        for _ in range(max(0, n_verts - 1)):
            pieces.append({"posX": 0.0, "posY": 0.0, "texX": 0, "texY": 0, "width": 1, "height": 1})
        wflz.set_frame_image(frs[fi], frame_img, pieces=pieces, update_bounds=True)


def patch_end_screens(src_pak_dir: Path) -> None:
    # Single crisp Cyrillic calligraphic 'Кінець' matching original height (~61px)
    sp = render_binary_text("Кінець", 74, max_w=246, max_h=60, alpha_thresh=105)
    canvas = pad_to_mult4(center_on_canvas(sp, 250, 62))
    print(f"Rendered 'Кінець' sprite: {sp.size} -> canvas {canvas.size}")

    # 1. credits_pridemoorPost_king/menus/theEndFrame.anb (static, pos -133, -54, center (-8, -23.5))
    src_frame = src_pak_dir / "credits_pridemoorPost_king/menus/theEndFrame.anb"
    mf = wflz.load_anb(src_frame)
    wflz.set_frame_image(wflz.get_nodes(10, mf["Node"], [])[0], canvas, pos_origin=(-133.0, -54.0), update_bounds=True)
    wflz.save_anb(mf, OUT_ANB_DIR / "credits_pridemoorPost_king/menus/theEndFrame.anb")

    # 2. dream_sequence_end/levels/tilesets/dream_sequence/animatedTiles/theEnd.anb
    # Original center: pos=(-75,-69), size=(147,114) -> center=(-1.5, -12)
    src_end = src_pak_dir / "dream_sequence_end/levels/tilesets/dream_sequence/animatedTiles/theEnd.anb"
    me = wflz.load_anb(src_end)
    build_the_end_reveal_frames(me, sp, 250, 64, center_x=-1.5, center_y=-12.0)
    wflz.save_anb(me, OUT_ANB_DIR / "dream_sequence_end/levels/tilesets/dream_sequence/animatedTiles/theEnd.anb")

    # 3. dream_sequence_end_specter & credits_pridemoorPost_king theEndSpecter.anb
    # Original center: pos=(-133,-54), size=(250,61) -> center=(-8, -23.5)
    src_spec = src_pak_dir / "dream_sequence_end_specter/levels/tilesets_v2/sepia/animatedTiles/theEndSpecter.anb"
    ms = wflz.load_anb(src_spec)
    build_the_end_reveal_frames(ms, sp, 250, 64, center_x=-8.0, center_y=-23.5)
    out_spec = OUT_ANB_DIR / "dream_sequence_end_specter/levels/tilesets_v2/sepia/animatedTiles/theEndSpecter.anb"
    wflz.save_anb(ms, out_spec)
    out_spec2 = OUT_ANB_DIR / "credits_pridemoorPost_king/levels/tilesets_v2/sepia/animatedTiles/theEndSpecter.anb"
    out_spec2.parent.mkdir(parents=True, exist_ok=True)
    out_spec2.write_bytes(out_spec.read_bytes())

    # Previews
    prev = Image.new("RGBA", (canvas.width + 24, canvas.height + 24), (16, 16, 40, 255))
    prev.alpha_composite(canvas, (12, 12))
    prev.resize((prev.width * 2, prev.height * 2), Image.NEAREST).save(PREVIEW_DIR / "theEnd_final.png")

    # Strip preview of animation frames 20, 45, 70, 99
    strip = Image.new("RGBA", (260 * 4, 80), (16, 16, 40, 255))
    frs = wflz.get_nodes(10, ms["Node"], [])
    for idx, fi in enumerate((20, 45, 70, 99)):
        im = wflz.frame_atlas_image(frs[fi])
        strip.alpha_composite(im, (idx * 260 + 10, 8))
    strip.save(PREVIEW_DIR / "theEnd_anim_strip.png")
    print("Patched theEndFrame.anb, theEnd.anb, and both theEndSpecter.anb")


def main() -> None:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    OUT_ANB_DIR.mkdir(parents=True, exist_ok=True)
    src_pak_dir = Path(r"C:\Users\nyaks\.gemini\antigravity-cli\brain\3778c7fa-1c65-4042-b219-e1f37bb4ff51\scratch\extra_anbs")
    patch_hud_coop()
    patch_game_over(src_pak_dir)
    patch_end_screens(src_pak_dir)


if __name__ == "__main__":
    main()
