#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build full Ukrainian localization .pak release (slot: deu / German) in ./work/dist/."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import struct
import sys
from collections import defaultdict
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import validate as val  # noqa: E402
from build_fonts import build_press_start_ukr, build_small_fonts_for_deu  # noqa: E402
from loc_tables import read_stb, read_stl, update_stb_column, write_stl  # noqa: E402
from repack import pack_pak_dir  # noqa: E402

BASE_PAKS = ("loctext_deu", "global_free", "credits_roll", "global_vram")
ENG_PAK = "loctext_eng"

TAG_RE = re.compile(r"</?(?:f|s|w|b)\b[^>]*>")
TOKEN_RE = re.compile(r"\[!([A-Za-z_]+)\]")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_fnt_ids(fnt_path: Path) -> tuple[int, set[int]]:
    lines = fnt_path.read_text(encoding="utf-8").splitlines()
    declared = -1
    ids: list[int] = []
    for line in lines:
        if line.startswith("chars count="):
            declared = int(line.split("=", 1)[1].strip())
        elif line.startswith("char "):
            m = re.search(r"\bid=(\d+)", line)
            if m:
                ids.append(int(m.group(1)))
    if declared != len(ids):
        raise AssertionError(f"{fnt_path}: chars count={declared} != actual char lines={len(ids)}")
    return declared, set(ids)


def strip_for_font(text: str) -> str:
    return TOKEN_RE.sub("X", TAG_RE.sub("", text))


def check_final_text(label: str, text: str, ps_ids: set[int], b04_ids: set[int]) -> None:
    if "\\n" in text:
        raise ValueError(f"{label}: literal double-escaped \\\\n found in {text!r}")
    vis = strip_for_font(text).replace("\n", "")
    miss_ps = sorted({ch for ch in vis if ord(ch) not in ps_ids})
    if miss_ps:
        raise ValueError(f"{label}: chars missing in pressStart_8.fnt: {miss_ps!r}")
    miss_b04 = sorted({ch for ch in vis if ord(ch) not in b04_ids and ch not in {"©", "™"}})
    if miss_b04:
        raise ValueError(f"{label}: chars missing in 04b_03_10.fnt: {miss_b04!r}")


def unpack_pak_verify(pak_path: Path, out_dir: Path) -> None:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    data = pak_path.read_bytes()
    magic, file_count, hdr_offs, name_offs = struct.unpack("<IIQQ", data[:24])
    assert magic == 0, f"{pak_path}: bad magic {magic}"
    hdr_ptrs = struct.unpack(f"<{file_count}Q", data[hdr_offs : hdr_offs + 8 * file_count])
    name_ptrs = struct.unpack(f"<{file_count}Q", data[name_offs : name_offs + 8 * file_count])
    for i in range(file_count):
        noff = name_ptrs[i]
        name = data[noff : data.index(b"\x00", noff)].decode("utf-8")
        sz, time, _h, _fl, _sp, pad = struct.unpack("<QQIIII", data[hdr_ptrs[i] : hdr_ptrs[i] + 32])
        assert time == 0 and pad == 0, f"{pak_path}:{name}: unexpected time={time} pad={pad}"
        payload = data[hdr_ptrs[i] + 32 : hdr_ptrs[i] + 32 + sz]
        dst = out_dir / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(payload)


def load_all_chunks(chunks_root: Path) -> tuple[dict[int, str], dict[int, str], dict[int, str], dict[int, str], dict[str, list[tuple[int, str, str]]]]:
    dialogue: dict[int, str] = {}
    menus: dict[int, str] = {}
    speakers: dict[int, str] = {}
    credits: dict[int, str] = {}
    campaign_samples: dict[str, list[tuple[int, str, str]]] = defaultdict(list)

    for fp in sorted(chunks_root.rglob("*.json")):
        if fp.name == "manifest.json":
            continue
        rows = json.loads(fp.read_text(encoding="utf-8"))
        name = fp.name
        if "dialogue" in name:
            for r in rows:
                idx = int(r["index"])
                if idx in dialogue:
                    raise ValueError(f"Duplicate dialogue index {idx} in {fp}")
                dialogue[idx] = r["ukr"]
                camp = r.get("campaign") or "Other"
                if r["ukr"] and len(campaign_samples[camp]) < 5:
                    campaign_samples[camp].append((idx, r["id"], r["ukr"]))
        elif "speaker" in name:
            for r in rows:
                idx = int(r["row"])
                if idx in speakers:
                    raise ValueError(f"Duplicate speaker row {idx} in {fp}")
                speakers[idx] = r["ukr"]
        elif "credit" in name:
            for r in rows:
                idx = int(r["row"])
                if idx in credits:
                    raise ValueError(f"Duplicate credit row {idx} in {fp}")
                credits[idx] = r["ukr"]
        else:
            for r in rows:
                idx = int(r["index"])
                if idx in menus:
                    raise ValueError(f"Duplicate menus index {idx} in {fp}")
                menus[idx] = r["ukr"]

    return dialogue, menus, speakers, credits, campaign_samples


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build full Ukrainian localization release in ./work/dist/.")
    parser.add_argument("--chunks-dir", default="translations", help="Translation chunks root directory")
    parser.add_argument("--unpacked-dir", default="work/unpacked", help="Clean unpacked root directory")
    parser.add_argument("--build-dir", default="work/release_build", help="Staging build directory")
    parser.add_argument("--dist-dir", default="work/dist", help="Output .pak directory")
    parser.add_argument("--verify-dir", default="work/release_verify", help="Round-trip unpack verify directory")
    parser.add_argument("--variant", choices=("safe", "tall"), default="tall", help="Uppercase Ґ variant")
    parser.add_argument("--patch-eng-label", action="store_true", help="Also build loctext_eng.pak with language_german='Українська'")
    parser.add_argument("--skip-validate", action="store_true", help="Skip pre-build validate.py check")
    args = parser.parse_args(argv)

    chunks_root = Path(args.chunks_dir)
    unpacked_root = Path(args.unpacked_dir)
    build_root = Path(args.build_dir)
    dist_root = Path(args.dist_dir)
    verify_root = Path(args.verify_dir)

    # 1. Final validation
    if not args.skip_validate:
        print("=== Step 1: Running validate.py on chunks ===")
        rc = val.main([str(chunks_root)])
        if rc != 0:
            print("Aborting release build: validate.py returned errors!", file=sys.stderr)
            return rc

    # 2. Prepare clean build workspace from ./work/unpacked/
    print("\n=== Step 2: Preparing ./work/release_build/ ===")
    for d in (build_root, dist_root, verify_root):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)

    paks_to_build = list(BASE_PAKS) + ([ENG_PAK] if args.patch_eng_label else [])
    for name in paks_to_build:
        shutil.copytree(unpacked_root / name, build_root / name)

    # 3. Patch fonts (variant=tall, Ґ/ґ, toUpper 996/998/999, Cyrillic in 04b_03_10)
    print(f"\n=== Step 3: Patching fonts (variant={args.variant}) ===")
    build_press_start_ukr(
        in_dir=unpacked_root / "global_vram/fonts",
        out_dir=build_root / "global_vram/fonts",
        variant=args.variant,
        preview_path="work/preview/pressStart_8_release_preview.png",
    )
    build_small_fonts_for_deu(
        in_dir=unpacked_root / "global_vram/fonts",
        out_dir=build_root / "global_vram/fonts",
    )

    ps_count, ps_ids = parse_fnt_ids(build_root / "global_vram/fonts/pressStart_8.fnt")
    b04_count, b04_ids = parse_fnt_ids(build_root / "global_vram/fonts/04b_03_10.fnt")
    px_count, px_ids = parse_fnt_ids(build_root / "global_vram/fonts/pixelCyr_7.fnt")
    for cid in (1168, 1169, 996, 998, 999):
        assert cid in ps_ids and cid in b04_ids and cid in px_ids, f"Missing alias/glyph id={cid}"

    # 4. Build string tables
    print("\n=== Step 4: Building string tables ===")
    dialogue_map, menus_map, speakers_map, credits_map, campaign_samples = load_all_chunks(chunks_root)
    print(
        f"  Loaded: dialogue={len(dialogue_map)}, menus={len(menus_map)}, "
        f"speakers={len(speakers_map)}, credits={len(credits_map)}"
    )
    assert len(dialogue_map) == 2922, f"Expected 2922 dialogue rows, got {len(dialogue_map)}"
    assert len(menus_map) == 3161, f"Expected 3161 menus rows, got {len(menus_map)}"
    assert len(speakers_map) == 222, f"Expected 222 speakers rows, got {len(speakers_map)}"
    assert len(credits_map) == 49, f"Expected 49 credits rows, got {len(credits_map)}"
    assert menus_map[20] == "ГРАТИ", f"title_start must be 'ГРАТИ', got {menus_map[20]!r}"
    assert menus_map[1349] == "Українська", f"language_german must be 'Українська', got {menus_map[1349]!r}"

    # Validate every final character & newline encoding before writing binary tables
    for idx, txt in dialogue_map.items():
        check_final_text(f"dialogue[{idx}]", txt, ps_ids, b04_ids)
    for idx, txt in menus_map.items():
        check_final_text(f"menus[{idx}]", txt, ps_ids, b04_ids)
    for idx, txt in speakers_map.items():
        check_final_text(f"speakers[{idx}]", txt, ps_ids, b04_ids)
    for idx, txt in credits_map.items():
        check_final_text(f"credits[{idx}]", txt, ps_ids, b04_ids)
    print("  Font & newline checks passed on all 6,354 translated rows.")

    # Write dialogue_deu.stl
    dlg_path = build_root / "loctext_deu/loctext/dialogue_deu.stl"
    d_magic, _dr, _dc, d_tbl = read_stl(dlg_path)
    assert d_tbl[0][0] == "German"
    for idx, txt in dialogue_map.items():
        d_tbl[idx][0] = txt
    write_stl(dlg_path, d_tbl, magic=d_magic)

    # Write menus_deu.stl
    menus_path = build_root / "loctext_deu/loctext/menus_deu.stl"
    m_magic, _mr, _mc, m_tbl = read_stl(menus_path)
    assert m_tbl[0][0] == "German"
    for idx, txt in menus_map.items():
        m_tbl[idx][0] = txt
    write_stl(menus_path, m_tbl, magic=m_magic)

    # Update speakers.stb & credits.stb German columns
    spk_path = build_root / "global_free/dialogue/speakers.stb"
    update_stb_column(spk_path, spk_path, "German", speakers_map)

    crd_path = build_root / "credits_roll/menus/credits.stb"
    update_stb_column(crd_path, crd_path, "German", credits_map)

    # Optional: patch language_german label in loctext_eng.pak
    if args.patch_eng_label:
        eng_menus_path = build_root / "loctext_eng/loctext/menus_eng.stl"
        em_magic, _, _, em_tbl = read_stl(eng_menus_path)
        assert em_tbl[0][0] == "English"
        em_tbl[1349][0] = "Українська"
        write_stl(eng_menus_path, em_tbl, magic=em_magic)

    # 5. Pack .pak archives into ./work/dist/
    print(f"\n=== Step 5: Packing {dist_root}/*.pak (patch_eng_label={args.patch_eng_label}) ===")
    packed_info: list[tuple[str, int, str]] = []
    for name in paks_to_build:
        out_pak = pack_pak_dir(build_root / name, dist_root / f"{name}.pak")
        sz = out_pak.stat().st_size
        h = sha256_file(out_pak)
        packed_info.append((out_pak.name, sz, h))
        print(f"  {out_pak.name:18s}: {sz:10d} B | sha256={h}")

    # 6. Round-trip verification in ./work/release_verify/
    print(f"\n=== Step 6: Round-trip verification in {verify_root} ===")
    for name in paks_to_build:
        unpack_pak_verify(dist_root / f"{name}.pak", verify_root / name)

    _, vd_rows, vd_cols, vd = read_stl(verify_root / "loctext_deu/loctext/dialogue_deu.stl")
    assert vd_rows == 2923 and vd_cols == 1 and vd[0][0] == "German"
    for idx, txt in dialogue_map.items():
        assert vd[idx][0] == txt, f"dialogue[{idx}] round-trip mismatch"

    _, vm_rows, vm_cols, vm = read_stl(verify_root / "loctext_deu/loctext/menus_deu.stl")
    assert vm_rows == 3162 and vm_cols == 1 and vm[0][0] == "German"
    for idx, txt in menus_map.items():
        assert vm[idx][0] == txt, f"menus[{idx}] round-trip mismatch"
    assert vm[20][0] == "ГРАТИ" and vm[1349][0] == "Українська"

    v_spk = read_stb(verify_root / "global_free/dialogue/speakers.stb")
    assert len(v_spk) == 226
    spk_deu_col = v_spk[0].index("German")
    for idx, txt in speakers_map.items():
        assert v_spk[idx][spk_deu_col] == txt, f"speakers[{idx}] round-trip mismatch"

    v_crd = read_stb(verify_root / "credits_roll/menus/credits.stb")
    assert len(v_crd) == 362
    crd_deu_col = v_crd[0].index("German")
    for idx, txt in credits_map.items():
        assert v_crd[idx][crd_deu_col] == txt, f"credits[{idx}] round-trip mismatch"

    if args.patch_eng_label:
        _, _, _, vem = read_stl(verify_root / "loctext_eng/loctext/menus_eng.stl")
        assert vem[0][0] == "English" and vem[1349][0] == "Українська"

    v_ps_cnt, v_ps_ids = parse_fnt_ids(verify_root / "global_vram/fonts/pressStart_8.fnt")
    v_b04_cnt, v_b04_ids = parse_fnt_ids(verify_root / "global_vram/fonts/04b_03_10.fnt")
    v_px_cnt, v_px_ids = parse_fnt_ids(verify_root / "global_vram/fonts/pixelCyr_7.fnt")
    assert v_ps_cnt == ps_count and v_b04_cnt == b04_count and v_px_cnt == px_count
    for cid in (1168, 1169, 996, 998, 999):
        assert cid in v_ps_ids and cid in v_b04_ids and cid in v_px_ids

    # Count non-empty missing translations in the built STL (against English reference)
    _, _, _, d_eng = read_stl(unpacked_root / "loctext_eng/loctext/dialogue_eng.stl")
    _, _, _, m_eng = read_stl(unpacked_root / "loctext_eng/loctext/menus_eng.stl")
    miss_dlg = sum(1 for i in range(1, 2923) if d_eng[i][0] and not vd[i][0])
    miss_mnu = sum(1 for i in range(1, 3162) if m_eng[i][0] and not vm[i][0])
    print(
        f"  Round-trip tables OK: dialogue={vd_rows} (missing={miss_dlg}), menus={vm_rows} (missing={miss_mnu}), "
        f"speakers={len(v_spk)}, credits={len(v_crd)}"
    )
    print(
        f"  Round-trip fonts OK: pressStart_8={v_ps_cnt}, 04b_03_10={v_b04_cnt}, pixelCyr_7={v_px_cnt} "
        f"(aliases 1168/1169/996/998/999 verified)"
    )

    print("\n=== Samples by campaign (round-tripped) ===")
    for camp in sorted(campaign_samples):
        print(f"  [{camp}]")
        for idx, rid, _orig in campaign_samples[camp][:5]:
            print(f"    #{idx} {rid}: {vd[idx][0]!r}")

    print("  [speakers.stb]")
    for idx in sorted(speakers_map)[:5]:
        print(f"    row {idx}: {v_spk[idx][spk_deu_col]!r}")

    print("  [credits.stb]")
    for idx in sorted(credits_map)[:5]:
        print(f"    row {idx}: {v_crd[idx][crd_deu_col]!r}")

    print("\nRELEASE BUILD SUCCESS!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
