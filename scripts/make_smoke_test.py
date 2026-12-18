#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build Ukrainian smoke-test .pak distribution (slot: deu / German) in ./work/smoke_dist/."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import struct
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_fonts import build_press_start_ukr, build_small_fonts_for_deu
from loc_tables import read_stb, read_stl, update_stb_column, write_stl
from repack import pack_pak_dir

BASE_PAKS = ("loctext_deu", "global_free", "credits_roll", "global_vram")
ENG_PAK = "loctext_eng"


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


def strip_markup(text: str) -> str:
    text = re.sub(r"</?(?:f|s|w|b)(?:\s+[^>]*)?>", "", text)
    text = re.sub(r"\[[^\]]+\]", "", text)
    return text


def extract_tags(text: str) -> list[str]:
    return re.findall(r"<[^>]+>|%[0-9.]*[a-zA-Z%]|@[a-zA-Z]|\[[^\]]+\]", text)


def validate_text_chars(label: str, text: str, fnt_ids: set[int], eng_ref: str | None = None) -> None:
    if "\u02bc" in text:
        raise ValueError(f"{label}: forbidden apostrophe U+02BC found; use U+2019 (’)")
    if re.search(r"(?:[\u0400-\u04FF][A-Za-z]|[A-Za-z][\u0400-\u04FF])", strip_markup(text)):
        raise ValueError(f"{label}: suspicious Latin/Cyrillic mix in {text!r}")
    visible = strip_markup(text).replace("\n", "")
    missing = [ch for ch in visible if ord(ch) not in fnt_ids]
    if missing:
        raise ValueError(f"{label}: characters missing from font: {missing!r}")
    if eng_ref is not None and extract_tags(eng_ref) != extract_tags(text):
        # Allow Body Swap pruning in dialogue lines where [ShoK] etc. were stripped,
        # otherwise enforce exact tag match.
        eng_no_bs = [t for t in extract_tags(eng_ref) if not (t.startswith("[") and not t.startswith("[!Fairy_"))]
        ukr_no_bs = [t for t in extract_tags(text) if not (t.startswith("[") and not t.startswith("[!Fairy_"))]
        if eng_no_bs != ukr_no_bs:
            raise ValueError(f"{label}: tag mismatch vs ENG: {eng_no_bs} vs {ukr_no_bs}")


def unpack_pak_verify(pak_path: Path, out_dir: Path) -> None:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    data = pak_path.read_bytes()
    magic, file_count, hdr_offs, name_offs = struct.unpack("<IIQQ", data[:24])
    assert magic == 0
    hdr_ptrs = struct.unpack(f"<{file_count}Q", data[hdr_offs : hdr_offs + 8 * file_count])
    name_ptrs = struct.unpack(f"<{file_count}Q", data[name_offs : name_offs + 8 * file_count])
    for i in range(file_count):
        noff = name_ptrs[i]
        name = data[noff : data.index(b"\x00", noff)].decode("utf-8")
        sz, time, _h, _fl, _sp, pad = struct.unpack("<QQIIII", data[hdr_ptrs[i] : hdr_ptrs[i] + 32])
        assert time == 0 and pad == 0
        payload = data[hdr_ptrs[i] + 32 : hdr_ptrs[i] + 32 + sz]
        dst = out_dir / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(payload)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build Ukrainian smoke-test .pak files (deu slot) in ./work/smoke_dist/")
    parser.add_argument("--variant", choices=("safe", "tall"), default="tall", help="Uppercase Ґ variant (default: tall)")
    parser.add_argument("--patch-eng-label", action="store_true", help="Also build loctext_eng.pak with language_german='Українська'")
    parser.add_argument("--dist-dir", default="work/smoke_dist", help="Output dist directory")
    args = parser.parse_args(argv)

    unpacked_root = Path("work/unpacked")
    build_root = Path("work/smoke_build")
    dist_root = Path(args.dist_dir)
    verify_root = Path("work/smoke_verify")
    menu_draft_path = Path("work/smoke_menu_draft.json")

    for d in (build_root, dist_root, verify_root):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True, exist_ok=True)

    paks_to_build = list(BASE_PAKS) + ([ENG_PAK] if args.patch_eng_label else [])
    for name in paks_to_build:
        shutil.copytree(unpacked_root / name, build_root / name)

    # 1. Patch pressStart_8 + 04b_03_10 + pixelCyr_7 aliases
    build_press_start_ukr(
        in_dir=unpacked_root / "global_vram/fonts",
        out_dir=build_root / "global_vram/fonts",
        variant=args.variant,
        preview_path="work/preview/pressStart_8_preview.png",
    )
    build_small_fonts_for_deu(
        in_dir=unpacked_root / "global_vram/fonts",
        out_dir=build_root / "global_vram/fonts",
    )

    ps_count, ps_ids = parse_fnt_ids(build_root / "global_vram/fonts/pressStart_8.fnt")
    b04_count, b04_ids = parse_fnt_ids(build_root / "global_vram/fonts/04b_03_10.fnt")
    px_count, px_ids = parse_fnt_ids(build_root / "global_vram/fonts/pixelCyr_7.fnt")
    for cid in (1168, 1169, 996, 998, 999):
        assert cid in ps_ids and cid in b04_ids and cid in px_ids

    # 2. Load English references for tag verification
    _, _, _, m_eng_tbl = read_stl(unpacked_root / "loctext_eng/loctext/menus_eng.stl")
    _, _, _, d_eng_tbl = read_stl(unpacked_root / "loctext_eng/loctext/dialogue_eng.stl")

    # 3. Apply navigation menu draft + battle_storybook test into menus_deu.stl
    menus_path = build_root / "loctext_deu/loctext/menus_deu.stl"
    m_magic, _m_rows, _m_cols, m_tbl = read_stl(menus_path)
    assert m_tbl[0][0] == "German"

    draft_items = json.loads(menu_draft_path.read_text(encoding="utf-8"))
    menus_edits: dict[int, str] = {int(item["index"]): item["ukr"] for item in draft_items}
    menus_edits[3062] = (
        "[!ShoK] почув гучний\nтріск і прокинувся в… колізеї?\n"
        "та [ShoK]він же точно був у таборі,\nі [ShoK]йому снився сон."
    )

    for idx, val in menus_edits.items():
        validate_text_chars(f"menus[{idx}]", val, ps_ids, eng_ref=m_eng_tbl[idx][0])
        miss_04b = sorted({ch for ch in strip_markup(val).replace("\n", "") if ord(ch) not in b04_ids})
        if miss_04b:
            print(f"Note: menus[{idx}] has chars absent in 04b_03_10/pixelCyr_7 (OK if pressStart_8): {miss_04b}")
        m_tbl[idx][0] = val
    write_stl(menus_path, m_tbl, magic=m_magic)

    # 4. Apply dialogue smoke-test edits into dialogue_deu.stl
    dlg_path = build_root / "loctext_deu/loctext/dialogue_deu.stl"
    d_magic, _d_rows, _d_cols, d_tbl = read_stl(dlg_path)
    assert d_tbl[0][0] == "German"

    dlg_edits = {
        75: "<f cn=bk>Чорний лицарю</f>, слава богам, ти тут! <f cn=sk>Лопатяний лицар</f> поранений: Ґудзик, ґанок, Їжак, Єнот, Іскра’… ©",
        2575: "О! Це ж [!Fairy_ShoK], сама незламність! Цей бешкетник ніколи не здається!",
        2916: "ге-ге. мій <w>світлий</w> бік. тьху. [!E] зрадіє, почувши, що я тебе здолав.",
    }
    for idx, val in dlg_edits.items():
        validate_text_chars(f"dialogue[{idx}]", val, ps_ids, eng_ref=d_eng_tbl[idx][0])
        d_tbl[idx][0] = val
    write_stl(dlg_path, d_tbl, magic=d_magic)

    # 5. Update German column in speakers.stb and credits.stb
    speakers_path = build_root / "global_free/dialogue/speakers.stb"
    spk_edit = {5: "<f cn=bk>Чорний лицар (Ґґ)</f>"}
    validate_text_chars("speakers[5]", spk_edit[5], ps_ids)
    update_stb_column(speakers_path, speakers_path, "German", spk_edit)

    credits_path = build_root / "credits_roll/menus/credits.stb"
    crd_edit = {1: "<f cn=sk>Лопата надії (Ґґ)</f>"}
    validate_text_chars("credits[1]", crd_edit[1], ps_ids)
    update_stb_column(credits_path, credits_path, "German", crd_edit)

    # 6. Optional --patch-eng-label: change only language_german (1349) in menus_eng.stl
    if args.patch_eng_label:
        eng_menus_path = build_root / "loctext_eng/loctext/menus_eng.stl"
        em_magic, _, _, em_tbl = read_stl(eng_menus_path)
        assert em_tbl[0][0] == "English"
        em_tbl[1349][0] = "Українська"
        write_stl(eng_menus_path, em_tbl, magic=em_magic)

    # 7. Pack all target .pak archives
    print(f"\n=== Packed {dist_root}/*.pak (variant={args.variant}, patch_eng_label={args.patch_eng_label}) ===")
    for name in paks_to_build:
        out_pak = pack_pak_dir(build_root / name, dist_root / f"{name}.pak")
        print(f"  {out_pak.name:18s}: {out_pak.stat().st_size:8d} B | sha256={sha256_file(out_pak)}")

    # 8. Reverse-unpack verification
    for name in paks_to_build:
        unpack_pak_verify(dist_root / f"{name}.pak", verify_root / name)

    _, _, _, vm = read_stl(verify_root / "loctext_deu/loctext/menus_deu.stl")
    assert vm[0][0] == "German"
    for idx, val in menus_edits.items():
        assert vm[idx][0] == val, f"Mismatch menus[{idx}]"

    _, _, _, vd = read_stl(verify_root / "loctext_deu/loctext/dialogue_deu.stl")
    assert vd[0][0] == "German"
    for idx, val in dlg_edits.items():
        assert vd[idx][0] == val, f"Mismatch dialogue[{idx}]"

    v_spk = read_stb(verify_root / "global_free/dialogue/speakers.stb")
    assert v_spk[5][v_spk[0].index("German")] == spk_edit[5]

    v_crd = read_stb(verify_root / "credits_roll/menus/credits.stb")
    assert v_crd[1][v_crd[0].index("German")] == crd_edit[1]

    if args.patch_eng_label:
        _, _, _, vem = read_stl(verify_root / "loctext_eng/loctext/menus_eng.stl")
        assert vem[0][0] == "English" and vem[1349][0] == "Українська"

    v_ps_cnt, v_ps_ids = parse_fnt_ids(verify_root / "global_vram/fonts/pressStart_8.fnt")
    v_b04_cnt, v_b04_ids = parse_fnt_ids(verify_root / "global_vram/fonts/04b_03_10.fnt")
    assert v_ps_cnt == ps_count and v_b04_cnt == b04_count
    for cid in (1168, 1169, 996, 998, 999):
        assert cid in v_ps_ids and cid in v_b04_ids

    print(
        f"\nVerify OK: variant={args.variant}, menus_edited={len(menus_edits)}, "
        f"pressStart_8 chars={v_ps_cnt}, 04b_03_10 chars={v_b04_cnt}, pixelCyr_7 chars={px_count}."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
