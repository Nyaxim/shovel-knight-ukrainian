#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Patch ЛИЦАР ЛОПАТИ into all Western titleScreen.anb frames (f0, f4, f7, f9, f11, f13)."""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

TS_DIR = Path("work/preview/hud_all/titleScreen")
LOGO_F0 = TS_DIR / "1313162854/frame_0.png"

# Backup of original frames is taken from work/unpacked/global/menus/titleScreen.anb?
# We already have the unpacked PNGs right in TS_DIR! Save a one-time clean backup of f13 only if not backed up.
F13_BACKUP = Path("work/preview/hud_all/titleScreen_f13_orig.png")


def reassemble(im: Image.Image, pieces: list[dict], base_x: int = -134, base_y: int = -104, w: int = 268, h: int = 120) -> Image.Image:
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for pc in pieces:
        crop = im.crop((pc["texX"], pc["texY"], pc["texX"] + pc["width"], pc["texY"] + pc["height"]))
        out.alpha_composite(crop, (int(pc["posX"]) - base_x, int(pc["posY"]) - base_y))
    return out


def scatter(assembled: Image.Image, orig_size: tuple[int, int], pieces: list[dict], base_x: int = -134, base_y: int = -104) -> Image.Image:
    out = Image.new("RGBA", orig_size, (0, 0, 0, 0))
    for pc in pieces:
        dx = int(pc["posX"]) - base_x
        dy = int(pc["posY"]) - base_y
        crop = assembled.crop((dx, dy, dx + pc["width"], dy + pc["height"]))
        out.paste(crop, (pc["texX"], pc["texY"]))
    return out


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

    # 1. Patch frame_13 (SHOVEL KNIGHT / TREASURE TROVE, 268x120)
    f13_path = TS_DIR / frame_to_hash[13] / "frame_13.png"
    if not F13_BACKUP.exists():
        Image.open(f13_path).convert("RGBA").save(F13_BACKUP)
    f13_orig = Image.open(F13_BACKUP).convert("RGBA")

    f13_new = Image.new("RGBA", (268, 120), (0, 0, 0, 0))
    # Place ЛИЦАР ЛОПАТИ cleanly in y=0..96 (trim 2px bottom transparency from 268x100 if needed)
    f13_new.alpha_composite(logo, (0, 0))
    # Keep original ◆ TREASURE TROVE ◆ bar (y=96..120)
    bar = f13_orig.crop((0, 96, 268, 120))
    f13_new.paste(bar, (0, 96))
    f13_new.save(f13_path)

    # Update frame_13 pieces to full 268x120 + 13 1x1 dummies (keeps num_verts=14, hash_size=224)
    v13 = [c for c in frs[13]["children"] if c["type"] == 2][0]
    assert v13["body"]["num_verts"] == 14 and v13["body"]["hash_size"] == 224
    pieces13 = [{"posX": -134.0, "posY": -104.0, "texX": 0, "texY": 0, "width": 268, "height": 120}]
    for _ in range(13):
        pieces13.append({"posX": 0.0, "posY": 0.0, "texX": 0, "texY": 0, "width": 1, "height": 1})
    v13["body"]["pieces"] = pieces13
    meta_path.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")

    # Save preview of f13 on night-sky blue
    bg = Image.new("RGBA", (268 + 24, 120 + 24), (24, 24, 96, 255))
    bg.alpha_composite(f13_new, (12, 12))
    bg.resize((bg.width * 3, bg.height * 3), Image.NEAREST).save("work/preview/hud_all/f13_treasure_trove_preview.png")
    print(f"Patched f13 -> {f13_path}")

    # 2. Patch campaign logos: f4 (Plague), f7 (Specter), f9 (Shovel of Hope), f11 (King of Cards)
    # Keep each campaign's original subtitle pixels (y >= 92 in assembled space where logo is NOT gold/orange/black-top),
    # and replace the top SHOVEL KNIGHT region (y = 0..92) with our ЛИЦАР ЛОПАТИ logo!
    # Also save re-assembled preview of f9 (Shovel of Hope)!
    for fi, label, sub_y in [
        (4, "plague", 82),
        (7, "specter", 82),
        (9, "hope", 82),
        (11, "king", 82),
    ]:
        fp = TS_DIR / frame_to_hash[fi] / f"frame_{fi}.png"
        bk = Path(f"work/preview/hud_all/titleScreen_f{fi}_orig.png")
        if not bk.exists():
            Image.open(fp).convert("RGBA").save(bk)
        orig_im = Image.open(bk).convert("RGBA")
        vb = [c for c in frs[fi]["children"] if c["type"] == 2][0]["body"]
        pieces = vb["pieces"]

        # Find assembled canvas bounds
        min_px = int(min(pc["posX"] for pc in pieces))
        min_py = int(min(pc["posY"] for pc in pieces))
        max_px = int(max(pc["posX"] + pc["width"] for pc in pieces))
        max_py = int(max(pc["posY"] + pc["height"] for pc in pieces))
        aw, ah = max_px - min_px, max_py - min_py

        # Shift base so logo (posX=-134, posY=-104) aligns cleanly
        base_x, base_y = -134, -104
        cw, ch = max(268, max_px - base_x), max(120, max_py - base_y)
        asm = reassemble(orig_im, pieces, base_x=base_x, base_y=base_y, w=cw, h=ch)

        # Build new assembled image: clear top SHOVEL KNIGHT area (keeping subtitle pixels below sub_y!)
        new_asm = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        # Preserve subtitle region below sub_y (offset slightly down only if needed)
        sub_crop = asm.crop((0, sub_y, cw, ch))
        new_asm.alpha_composite(logo.resize((240, 88), Image.BOX) if label == "none" else logo.crop((0, 0, 268, 98)), (0, -6 if label != "hope" else -6))
        # Wait: keep subtitle crisp ON TOP so blue "Shovel of Hope" / green "Plague" never gets clipped!
        # Erase any residual orange SHOVEL KNIGHT serif pixels in subtitle strip? No — keep subtitle untouched where it sits below y=88!
        sub_only = asm.crop((0, 92, cw, ch))
        # Clean stray bottom-serif slivers of old K (orange/gold/cream/brown) in top strip of sub_only
        # (for blue/green/red subtitles it's safe to remove all warm serif colors at y < 7)
        if label in ("hope", "plague", "specter"):
            sp = sub_only.load()
            for sy in range(min(8, sub_only.height)):
                for sx in range(sub_only.width):
                    r, g, b, a = sp[sx, sy]
                    if a == 0:
                        continue
                    if label == "hope" and r > b + 20:
                        sp[sx, sy] = (0, 0, 0, 0)
                    elif label == "hope" and (r, g, b) == (0, 0, 0) and sy < 5:
                        sp[sx, sy] = (0, 0, 0, 0)
                    elif label == "plague" and r > g + 15:
                        sp[sx, sy] = (0, 0, 0, 0)
                    elif label == "specter" and g > 60 and r > 180 and b < 80:
                        sp[sx, sy] = (0, 0, 0, 0)
        elif label == "king":
            # For gold King of Cards subtitle, clear just the far-left K-foot sliver
            sp = sub_only.load()
            for sy in range(min(5, sub_only.height)):
                for sx in range(min(85, sub_only.width)):
                    sp[sx, sy] = (0, 0, 0, 0)
        clean_asm = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        # Re-scale logo nicely to fit y=0..90 (225x90 centered on 268!)
        logo_fit = logo.crop((14, 2, 254, 98)).resize((225, 90), Image.BOX)
        clean_asm.alpha_composite(logo_fit, ((268 - 225) // 2, 0))
        clean_asm.alpha_composite(sub_only, (0, 92))

        scattered = scatter(clean_asm, orig_im.size, pieces, base_x=base_x, base_y=base_y)
        scattered.save(fp)

        if fi == 9:
            pbg = Image.new("RGBA", (cw + 24, ch + 24), (24, 24, 96, 255))
            pbg.alpha_composite(clean_asm, (12, 12))
            pbg.resize((pbg.width * 3, pbg.height * 3), Image.NEAREST).save("work/preview/hud_all/f9_hope_preview.png")
        print(f"Patched f{fi} ({label}) -> {fp} (asm={cw}x{ch})")


if __name__ == "__main__":
    main()
