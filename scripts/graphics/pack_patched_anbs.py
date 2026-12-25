#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Inject patched ANB files into existing and extra .pak archives in work/dist/ and verify."""

from __future__ import annotations

import hashlib
import json
import shutil
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from repack import pack_pak_dir  # noqa: E402
BACKUP_DIR = ROOT / "backup_pak"
EXTRA_PAKS = ROOT / "work" / "extra_paks"
PATCHED_ANBS = ROOT / "work" / "patched_anbs"
DIST_DIR = ROOT / "work" / "dist"
STAGE_DIR = ROOT / "work" / "_anb_stage"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def read_pak_entries(pak_path: Path) -> tuple[dict[str, dict[str, int]], dict[str, bytes]]:
    data = pak_path.read_bytes()
    magic, count, hdr_offs, name_offs = struct.unpack("<IIQQ", data[:24])
    assert magic == 0, f"{pak_path}: bad magic {magic}"
    hdr_ptrs = struct.unpack(f"<{count}Q", data[hdr_offs : hdr_offs + 8 * count])
    name_ptrs = struct.unpack(f"<{count}Q", data[name_offs : name_offs + 8 * count])
    meta: dict[str, dict[str, int]] = {}
    files: dict[str, bytes] = {}
    for i in range(count):
        noff = name_ptrs[i]
        name = data[noff : data.index(b"\x00", noff)].decode("utf-8")
        sz, time_v, fhash, flags, specials, pad = struct.unpack("<QQIIII", data[hdr_ptrs[i] : hdr_ptrs[i] + 32])
        assert time_v == 0 and pad == 0, f"{pak_path}:{name}: unexpected header time={time_v} pad={pad}"
        meta[name] = {"filename_hash": fhash, "flags": flags, "specials": specials}
        files[name] = data[hdr_ptrs[i] + 32 : hdr_ptrs[i] + 32 + sz]
    return meta, files


def repack_with_replacements(src_pak: Path, replacements: dict[str, Path], dst_pak: Path) -> None:
    stage = STAGE_DIR / dst_pak.stem
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)

    meta, files = read_pak_entries(src_pak)
    for rel, payload in files.items():
        out_f = stage / rel
        out_f.parent.mkdir(parents=True, exist_ok=True)
        out_f.write_bytes(payload)

    for rel, repl_path in replacements.items():
        assert rel in meta, f"{src_pak.name} does not contain entry {rel!r}"
        assert repl_path.is_file(), f"Missing replacement {repl_path}"
        (stage / rel).write_bytes(repl_path.read_bytes())

    (stage / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    tmp_out = dst_pak.with_suffix(".pak.tmp")
    pack_pak_dir(stage, tmp_out)
    if dst_pak.exists():
        dst_pak.unlink()
    tmp_out.rename(dst_pak)


def main() -> None:
    if STAGE_DIR.exists():
        shutil.rmtree(STAGE_DIR)
    STAGE_DIR.mkdir(parents=True)

    # 1. Ensure clean originals of the 4 new extra paks exist in backup_pak/
    extra_names = (
        "battle_gameover.pak",
        "dream_sequence_end.pak",
        "dream_sequence_end_specter.pak",
        "credits_pridemoorPost_king.pak",
    )
    for name in extra_names:
        bk = BACKUP_DIR / name
        if not bk.exists():
            shutil.copy2(EXTRA_PAKS / name, bk)
            print(f"Backed up original {name} -> backup_pak/")

    # 2. Patch existing work/dist/global.pak (both titleScreen.anb and titleScreenBattle.anb!)
    global_repls = {
        "menus/titleScreenBattle.anb": PATCHED_ANBS / "global/menus/titleScreenBattle.anb",
    }
    ts_patched = PATCHED_ANBS / "global/menus/titleScreen.anb"
    if ts_patched.is_file():
        global_repls["menus/titleScreen.anb"] = ts_patched
    repack_with_replacements(
        DIST_DIR / "global.pak",
        global_repls,
        DIST_DIR / "global.pak",
    )

    # 3. Patch existing work/dist/global_free.pak (preserving HUD_border.anb & speakers.stb!)
    repack_with_replacements(
        DIST_DIR / "global_free.pak",
        {"HUD/HUD_border_coop.anb": PATCHED_ANBS / "global_free/HUD/HUD_border_coop.anb"},
        DIST_DIR / "global_free.pak",
    )

    # 4. Build the 4 new localized extra paks into work/dist/
    jobs = {
        "battle_gameover.pak": {
            "menus/battleGameOver.anb": PATCHED_ANBS / "battle_gameover/menus/battleGameOver.anb",
        },
        "dream_sequence_end.pak": {
            "levels/tilesets/dream_sequence/animatedTiles/theEnd.anb": PATCHED_ANBS / "dream_sequence_end/levels/tilesets/dream_sequence/animatedTiles/theEnd.anb",
        },
        "dream_sequence_end_specter.pak": {
            "levels/tilesets_v2/sepia/animatedTiles/theEndSpecter.anb": PATCHED_ANBS / "dream_sequence_end_specter/levels/tilesets_v2/sepia/animatedTiles/theEndSpecter.anb",
        },
        "credits_pridemoorPost_king.pak": {
            "menus/theEndFrame.anb": PATCHED_ANBS / "credits_pridemoorPost_king/menus/theEndFrame.anb",
            "levels/tilesets_v2/sepia/animatedTiles/theEndSpecter.anb": PATCHED_ANBS / "credits_pridemoorPost_king/levels/tilesets_v2/sepia/animatedTiles/theEndSpecter.anb",
        },
    }
    for pak_name, repls in jobs.items():
        repack_with_replacements(BACKUP_DIR / pak_name, repls, DIST_DIR / pak_name)

    # 5. Clean up staging dir
    shutil.rmtree(STAGE_DIR)

    # 6. Full verification: list all changed entries in EVERY work/dist/*.pak vs backup_pak/
    print("\n=== Full work/dist/ verification vs backup_pak/ ===")
    dist_paks = sorted(DIST_DIR.glob("*.pak"))
    for dp in dist_paks:
        bp = BACKUP_DIR / dp.name
        assert bp.is_file(), f"Missing backup for {dp.name}"
        _, a = read_pak_entries(bp)
        _, b = read_pak_entries(dp)
        diffs = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
        print(f"  {dp.name:32s} {dp.stat().st_size:10d} B | sha256={sha256_file(dp)[:16]}... | changed={diffs}")


if __name__ == "__main__":
    main()
