#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Split ./work/export/*.json into scene-coherent translation chunks ./translations/wave1..wave5."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from collections import defaultdict
from pathlib import Path


def scene_key_for_dialogue(row: dict) -> str:
    rid = row["id"]
    if not rid:
        return f"EMPTY_{row['index']}"
    # Group e.g. SKM_BK_Plains_BossIntro_01..08 -> SKM_BK_Plains_BossIntro
    parts = rid.split("_")
    if len(parts) >= 2 and parts[-1].isdigit():
        return "_".join(parts[:-1])
    if len(parts) >= 3 and parts[-2].isdigit():
        return "_".join(parts[:-2])
    return "_".join(parts[: min(3, len(parts))])


def group_dialogue_scenes(rows: list[dict]) -> list[list[dict]]:
    """Group dialogue rows into connected scenes using next_ids, trigger, and ID scene prefix."""
    by_id = {r["id"]: i for i, r in enumerate(rows) if r["id"]}
    parent = list(range(len(rows)))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    # 1. Link via next_ids
    for i, r in enumerate(rows):
        for nxt in r.get("next_ids", []):
            if nxt in by_id:
                union(i, by_id[nxt])

    # 2. Link via trigger (non-empty) and scene_key_for_dialogue
    by_trig: dict[str, int] = {}
    by_scene: dict[str, int] = {}
    for i, r in enumerate(rows):
        trig = r.get("trigger", "")
        if trig:
            if trig in by_trig:
                union(i, by_trig[trig])
            else:
                by_trig[trig] = i
        sk = scene_key_for_dialogue(r)
        if sk in by_scene:
            union(i, by_scene[sk])
        else:
            by_scene[sk] = i

    groups_map: dict[int, list[dict]] = defaultdict(list)
    for i, r in enumerate(rows):
        groups_map[find(i)].append(r)

    # Order scenes by first appearance index, and rows inside scene by index
    scenes = [sorted(g, key=lambda x: x["index"]) for g in groups_map.values()]
    scenes.sort(key=lambda g: g[0]["index"])
    return scenes


def pack_groups_into_chunks(groups: list[list[dict]], target_size: int = 250, hard_max: int = 310) -> list[list[dict]]:
    chunks: list[list[dict]] = []
    cur: list[dict] = []
    for g in groups:
        if cur and len(cur) + len(g) > hard_max:
            chunks.append(cur)
            cur = list(g)
        elif cur and len(cur) >= target_size:
            chunks.append(cur)
            cur = list(g)
        else:
            cur.extend(g)
            if len(cur) >= target_size:
                chunks.append(cur)
                cur = []
    if cur:
        chunks.append(cur)
    return chunks


def pack_flat_into_chunks(rows: list[dict], chunk_size: int = 250) -> list[list[dict]]:
    return [rows[i : i + chunk_size] for i in range(0, len(rows), chunk_size)]


def clean_dialogue_row(r: dict) -> dict:
    return {
        "index": r["index"],
        "id": r["id"],
        "campaign": r["campaign"],
        "speaker": r["speaker"],
        "trigger": r["trigger"],
        "branch": r["branch"],
        "next_ids": r["next_ids"],
        "eng": r["eng"],
        "tags_signature": r["tags_signature"],
        "ukr": "",
    }


def clean_menu_row(r: dict, pre_ukr: str = "") -> dict:
    return {
        "index": r["index"],
        "id": r["id"],
        "category": r["category"],
        "width_budget": r["width_budget"],
        "eng": r["eng"],
        "tags_signature": r["tags_signature"],
        "ukr": pre_ukr,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Chunk exported JSONs into ./translations/wave1..wave5.")
    parser.add_argument("--export-dir", default="work/export")
    parser.add_argument("--draft", default="work/smoke_menu_draft.json")
    parser.add_argument("--out-dir", default="translations")
    args = parser.parse_args(argv)

    exp = Path(args.export_dir)
    out = Path(args.out_dir)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)

    dlg_raw = json.loads((exp / "dialogue.json").read_text(encoding="utf-8"))
    mnu_raw = json.loads((exp / "menus.json").read_text(encoding="utf-8"))
    spk_raw = json.loads((exp / "speakers.json").read_text(encoding="utf-8"))
    crd_raw = json.loads((exp / "credits.json").read_text(encoding="utf-8"))

    draft_items = json.loads(Path(args.draft).read_text(encoding="utf-8"))
    draft_map = {int(x["index"]): x["ukr"] for x in draft_items}
    # Reset smoke-test temporary label on title_start (index 20)
    if 20 in draft_map:
        draft_map[20] = "ГРАТИ"

    manifest_files: list[dict] = []

    def write_chunk(wave: str, filename: str, kind: str, rows: list[dict]) -> None:
        wdir = out / wave
        wdir.mkdir(parents=True, exist_ok=True)
        fpath = wdir / filename
        fpath.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
        # Guarantee zero rus_ref / ref_deu fields
        for r in rows:
            assert "rus_ref" not in r and "ref_deu" not in r
        non_empty_eng = sum(1 for r in rows if r.get("eng", ""))
        pre_ukr = sum(1 for r in rows if r.get("ukr", ""))
        manifest_files.append({
            "wave": wave,
            "file": f"{wave}/{filename}",
            "kind": kind,
            "total_rows": len(rows),
            "non_empty_eng": non_empty_eng,
            "pretranslated_ukr": pre_ukr,
            "remaining_to_translate": max(0, non_empty_eng - pre_ukr),
        })

    # --- Partition dialogues ---
    w1_dlg = [clean_dialogue_row(r) for r in dlg_raw if r["id"].startswith(("SKM_", "Question_", "NPC_", "PRK_", "ToadsYesNo_")) or r["id"] == ""]
    w2_dlg_plk = [clean_dialogue_row(r) for r in dlg_raw if r["id"].startswith("PLK_")]
    w2_dlg_spk = [clean_dialogue_row(r) for r in dlg_raw if r["id"].startswith(("SPK_", "Missy_"))]
    w3_dlg = [clean_dialogue_row(r) for r in dlg_raw if r["id"].startswith(("KK_", "FairyQuestion_"))]
    w4_dlg = [clean_dialogue_row(r) for r in dlg_raw if r["id"].startswith("DEF_")]

    assert len(w1_dlg) + len(w2_dlg_plk) + len(w2_dlg_spk) + len(w3_dlg) + len(w4_dlg) == len(dlg_raw)

    # --- Partition menus ---
    w1_mnu_rows = [clean_menu_row(r, pre_ukr=draft_map[r["index"]]) for r in mnu_raw if r["index"] in draft_map]
    w2_mnu_rows = [clean_menu_row(r) for r in mnu_raw if r["index"] not in draft_map and r["id"].startswith(("alchemy_", "relic_", "armor_"))]
    w3_mnu_rows = [clean_menu_row(r) for r in mnu_raw if r["index"] not in draft_map and r["id"].startswith(("card_", "deck_", "king_"))]
    w4_mnu_rows = [clean_menu_row(r) for r in mnu_raw if r["index"] not in draft_map and r["id"].startswith("battle_")]
    used_mnu = {r["index"] for r in w1_mnu_rows + w2_mnu_rows + w3_mnu_rows + w4_mnu_rows}
    w5_mnu_rows = [clean_menu_row(r) for r in mnu_raw if r["index"] not in used_mnu]

    assert len(w1_mnu_rows) + len(w2_mnu_rows) + len(w3_mnu_rows) + len(w4_mnu_rows) + len(w5_mnu_rows) == len(mnu_raw)

    # --- Wave 1: speakers, nav menus, SoH + shared dialogues ---
    write_chunk("wave1", "speakers.json", "speakers", spk_raw)
    for i, ch in enumerate(pack_flat_into_chunks(w1_mnu_rows, 260), 1):
        write_chunk("wave1", f"menus_nav_{i:02d}.json", "menus", ch)
    for i, ch in enumerate(pack_groups_into_chunks(group_dialogue_scenes(w1_dlg), 250, 310), 1):
        write_chunk("wave1", f"dialogue_soh_{i:02d}.json", "dialogue", ch)

    # --- Wave 2: PLK, SPK, alchemy/relic/armor menus ---
    for i, ch in enumerate(pack_groups_into_chunks(group_dialogue_scenes(w2_dlg_plk), 250, 310), 1):
        write_chunk("wave2", f"dialogue_plk_{i:02d}.json", "dialogue", ch)
    for i, ch in enumerate(pack_groups_into_chunks(group_dialogue_scenes(w2_dlg_spk), 220, 290), 1):
        write_chunk("wave2", f"dialogue_spk_{i:02d}.json", "dialogue", ch)
    write_chunk("wave2", "menus_equipment_01.json", "menus", w2_mnu_rows)

    # --- Wave 3: KK dialogues + card/deck/king menus ---
    for i, ch in enumerate(pack_groups_into_chunks(group_dialogue_scenes(w3_dlg), 240, 300), 1):
        write_chunk("wave3", f"dialogue_kk_{i:02d}.json", "dialogue", ch)
    for i, ch in enumerate(pack_flat_into_chunks(w3_mnu_rows, 220), 1):
        write_chunk("wave3", f"menus_koc_{i:02d}.json", "menus", ch)

    # --- Wave 4: DEF dialogues + battle_* menus ---
    for i, ch in enumerate(pack_groups_into_chunks(group_dialogue_scenes(w4_dlg), 200, 310), 1):
        write_chunk("wave4", f"dialogue_def_{i:02d}.json", "dialogue", ch)
    for i, ch in enumerate(pack_flat_into_chunks(w4_mnu_rows, 250), 1):
        write_chunk("wave4", f"menus_battle_{i:02d}.json", "menus", ch)

    # --- Wave 5: remaining menus + credits ---
    # Group wave5 menus gently by prefix order so related items stay together
    w5_sorted = sorted(w5_mnu_rows, key=lambda r: (r["category"], r["index"]))
    for i, ch in enumerate(pack_flat_into_chunks(w5_sorted, 255), 1):
        write_chunk("wave5", f"menus_misc_{i:02d}.json", "menus", ch)
    write_chunk("wave5", "credits.json", "credits", crd_raw)

    # Summary
    by_wave: dict[str, dict[str, int]] = defaultdict(lambda: {"files": 0, "total_rows": 0, "non_empty_eng": 0, "pretranslated_ukr": 0, "remaining_to_translate": 0})
    for mf in manifest_files:
        w = by_wave[mf["wave"]]
        w["files"] += 1
        for k in ("total_rows", "non_empty_eng", "pretranslated_ukr", "remaining_to_translate"):
            w[k] += mf[k]

    manifest = {
        "summary": {
            "total_files": len(manifest_files),
            "total_rows": sum(m["total_rows"] for m in manifest_files),
            "non_empty_eng": sum(m["non_empty_eng"] for m in manifest_files),
            "pretranslated_ukr": sum(m["pretranslated_ukr"] for m in manifest_files),
            "remaining_to_translate": sum(m["remaining_to_translate"] for m in manifest_files),
        },
        "waves": dict(sorted(by_wave.items())),
        "files": manifest_files,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    print("Chunking complete:")
    for w, st in sorted(by_wave.items()):
        print(f"  {w}: files={st['files']:2d}, rows={st['total_rows']:4d}, non_empty={st['non_empty_eng']:4d}, pre={st['pretranslated_ukr']:3d}, todo={st['remaining_to_translate']:4d}")
    print("Total:", manifest["summary"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
