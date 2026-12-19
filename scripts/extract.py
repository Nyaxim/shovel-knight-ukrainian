#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Export English localization tables, metadata, and glossary bundle into ./work/export/."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from loc_tables import read_stb, read_stl

CREDITS_EXTRA_ROWS = (140, 142, 145, 149, 151, 156, 159, 347, 351)


def extract_tags_signature(text: str) -> list[str]:
    """Return ordered list of markup tags, format placeholders, @vars, and [...] tokens."""
    return re.findall(r"<[^>]+>|%[0-9.]*[a-zA-Z%]|@[a-zA-Z]|\[[^\]]+\]", text)


def campaign_from_dialogue_id(row_id: str) -> str:
    if not row_id:
        return "EMPTY"
    prefix = row_id.split("_", 1)[0]
    mapping = {
        "SKM": "Shovel of Hope",
        "PLK": "Plague of Shadows",
        "SPK": "Specter of Torment",
        "KK": "King of Cards",
        "DEF": "Showdown",
        "Question": "Shared Questions",
        "NPC": "Shared NPCs",
        "PRK": "Propeller Knight",
        "Missy": "Shared Missy",
        "ToadsYesNo": "Battletoads",
        "FairyQuestion": "Fairy Glade",
    }
    return mapping.get(prefix, prefix)


def load_width_budgets(csv_path: Path) -> dict[str, dict[str, int]]:
    budgets: dict[str, dict[str, int]] = {}
    if not csv_path.is_file():
        return budgets
    with open(csv_path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            budgets[row["prefix"]] = {
                "eng_p95_px": int(row["eng_p95_px"]),
                "eng_max_px": int(row["eng_max_px"]),
            }
    return budgets


def match_menu_prefix(key: str, budget_prefixes: list[str]) -> tuple[str, dict[str, int] | None]:
    # Check longest prefixes first so battle_storybook_ matches before battle_
    for p in sorted(budget_prefixes, key=len, reverse=True):
        if key.startswith(p):
            return p.rstrip("_"), None
    return (key.split("_", 1)[0] if key else "empty"), None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export Shovel Knight English texts to ./work/export/")
    parser.add_argument("--unpacked-dir", default="work/unpacked", help="Unpacked pak root")
    parser.add_argument("--out-dir", default="work/export", help="Output export directory")
    parser.add_argument("--budget-csv", default="glossary/ui_width_budget.csv", help="UI width budget CSV")
    args = parser.parse_args(argv)

    unpacked = Path(args.unpacked_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    budgets = load_width_budgets(Path(args.budget_csv))
    budget_prefixes = sorted(budgets.keys(), key=len, reverse=True)

    # 1. dialogue.json
    dlg_stm = read_stb(unpacked / "loctext_global/loctext/dialogue.stm")
    _, _, _, dlg_eng = read_stl(unpacked / "loctext_eng/loctext/dialogue_eng.stl")
    _, _, _, dlg_deu = read_stl(unpacked / "loctext_deu/loctext/dialogue_deu.stl")

    dialogue_items = []
    for i in range(1, len(dlg_eng)):
        meta = dlg_stm[i]
        row_id = meta[0]
        eng_txt = dlg_eng[i][0]
        deu_txt = dlg_deu[i][0]
        dialogue_items.append({
            "index": i,
            "id": row_id,
            "campaign": campaign_from_dialogue_id(row_id),
            "speaker": meta[2],
            "trigger": meta[3],
            "branch": meta[4],
            "next_ids": [x for x in meta[5:8] if x],
            "eng": eng_txt,
            "ref_deu": deu_txt,
            "ukr": "",
            "tags_signature": extract_tags_signature(eng_txt),
        })
    (out_dir / "dialogue.json").write_text(json.dumps(dialogue_items, ensure_ascii=False, indent=2), encoding="utf-8")

    # 2. menus.json
    mnu_stm = read_stb(unpacked / "loctext_global/loctext/menus.stm")
    _, _, _, mnu_eng = read_stl(unpacked / "loctext_eng/loctext/menus_eng.stl")
    _, _, _, mnu_deu = read_stl(unpacked / "loctext_deu/loctext/menus_deu.stl")

    menus_items = []
    for i in range(1, len(mnu_eng)):
        row_id = mnu_stm[i][0]
        eng_txt = mnu_eng[i][0]
        deu_txt = mnu_deu[i][0]
        matched_prefix = next((p for p in budget_prefixes if row_id.startswith(p)), None)
        category = matched_prefix.rstrip("_") if matched_prefix else (row_id.split("_", 1)[0] if row_id else "empty")
        menus_items.append({
            "index": i,
            "id": row_id,
            "category": category,
            "width_budget": budgets.get(matched_prefix) if matched_prefix else None,
            "eng": eng_txt,
            "ref_deu": deu_txt,
            "ukr": "",
            "tags_signature": extract_tags_signature(eng_txt),
        })
    (out_dir / "menus.json").write_text(json.dumps(menus_items, ensure_ascii=False, indent=2), encoding="utf-8")

    # 3. speakers.json
    spk_tbl = read_stb(unpacked / "global_free/dialogue/speakers.stb")
    s_hdr = spk_tbl[0]
    s_eng = s_hdr.index("English")
    speakers_items = []
    for r_idx, row in enumerate(spk_tbl[1:], 1):
        eng_txt = row[s_eng]
        if not eng_txt:
            continue
        speakers_items.append({
            "row": r_idx,
            "id": row[0],
            "speaker": row[1],
            "gender": row[2],
            "eng": eng_txt,
            "ukr": "",
        })
    (out_dir / "speakers.json").write_text(json.dumps(speakers_items, ensure_ascii=False, indent=2), encoding="utf-8")

    # 4. credits.json (all 49 localizable English rows: 40 non-empty Localize=='y' + 9 extra)
    crd_tbl = read_stb(unpacked / "credits_roll/menus/credits.stb")
    c_hdr = crd_tbl[0]
    c_loc = c_hdr.index("Localize")
    c_eng = c_hdr.index("English")
    credits_items = []
    for r_idx, row in enumerate(crd_tbl[1:], 1):
        eng_txt = row[c_eng]
        is_loc = row[c_loc].lower() == "y"
        if (is_loc and eng_txt) or (r_idx in CREDITS_EXTRA_ROWS):
            credits_items.append({
                "row": r_idx,
                "format": row[0],
                "version": row[4],
                "localize": row[c_loc],
                "eng": eng_txt,
                "ukr": "",
            })
    (out_dir / "credits.json").write_text(json.dumps(credits_items, ensure_ascii=False, indent=2), encoding="utf-8")

    # 5. Compact eng_full_for_glossary.txt (ONLY English + ID + Speaker + Category; no rus/deu!)
    g_lines = [
        "# Shovel Knight: Treasure Trove - Full English Source for Glossary & Style Guide",
        "",
        "## [SPEAKERS]",
    ]
    for it in speakers_items:
        g_lines.append(f"{it['id']}|{it['speaker']}|{it['gender']}: {it['eng']}")

    g_lines.append("\n## [DIALOGUE]")
    for it in dialogue_items:
        if not it["eng"]:
            continue
        txt = it["eng"].replace("\n", "\\n")
        g_lines.append(f"[{it['campaign']}] {it['id']} ({it['speaker'] or '-'}): {txt}")

    g_lines.append("\n## [MENUS]")
    for it in menus_items:
        if not it["eng"]:
            continue
        txt = it["eng"].replace("\n", "\\n")
        g_lines.append(f"[{it['category']}] {it['id']}: {txt}")

    g_lines.append("\n## [CREDITS]")
    for it in credits_items:
        txt = it["eng"].replace("\n", "\\n")
        g_lines.append(f"[{it['version'] or 'all'}|{it['format']}] row_{it['row']}: {txt}")

    glossary_path = out_dir / "eng_full_for_glossary.txt"
    glossary_text = "\n".join(g_lines) + "\n"
    glossary_path.write_text(glossary_text, encoding="utf-8")

    size_bytes = glossary_path.stat().st_size
    size_kb = size_bytes / 1024
    est_tokens_chars = len(glossary_text) / 3.7
    est_tokens_words = len(glossary_text.split()) * 1.45
    print(f"Exported to {out_dir}:")
    print(f"  dialogue.json: {len(dialogue_items)} rows")
    print(f"  menus.json:    {len(menus_items)} rows")
    print(f"  speakers.json: {len(speakers_items)} rows")
    print(f"  credits.json:  {len(credits_items)} rows")
    print(
        f"  eng_full_for_glossary.txt: {size_bytes} B ({size_kb:.2f} KB), "
        f"{len(glossary_text)} chars, ~{int(est_tokens_chars)}-{int(est_tokens_words)} tokens"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
