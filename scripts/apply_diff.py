#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Apply audited diff JSON entries to translations/<wave>/*.json safely."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import validate as val  # noqa: E402

CHUNKS_ROOT = Path("translations")
AUDIT_DIR = Path("work/audit")

# Explicitly excluded patches (file, index, id) -> reason
SKIP_KEYS: dict[tuple[str, int, str], str] = {
    ("menus_nav_01.json", 1349, "language_german"): "keep 'Українська' (working localization slot)",
    ("menus_nav_01.json", 187, "option_subweaponInput"): "reject 'Доп.' (russism)",
    ("menus_nav_01.json", 188, "option_subweaponInput_title"): "reject 'Доп.' (russism)",
    ("menus_nav_01.json", 195, "option_relicIsAttack"): "reject 'Доп.' (russism)",
    ("menus_nav_01.json", 243, "bind_num_quickSubweapon"): "reject 'Доп.' (russism)",
    ("menus_nav_01.json", 267, "controls_button_subweapon"): "reject 'Доп.' (russism)",
    ("menus_nav_01.json", 268, "controls_button_subweapon_r"): "reject 'Доп.' (russism)",
    ("menus_nav_01.json", 269, "controls_button_subweapon_l"): "reject 'Доп.' (russism)",
    ("menus_nav_01.json", 192, "option_kk_subweaponInput"): "too long for options item; keep 'Цінності'",
    ("dialogue_soh_02.json", 284, "SKM_NPC_punGuy_21"): "deferred for manual polish",
    ("dialogue_soh_02.json", 501, "SKM_NPC_toader_44"): "deferred for manual polish",
    ("wave3/dialogue_kk_04.json", 2618, "KK_SSE_lostCity_01"): "rejected: current rhyme здоров/прийшов/знов is better than велетня/щодня",
    ("wave5/menus_misc_06.json", 1032, "songscroll_pl_13_desc"): "rejected: 'це сам себе' is ungrammatical Ukrainian",
}

# Manual overrides for proposed_ukr before applying
OVERRIDES: dict[tuple[str, int, str], str] = {
    ("dialogue_soh_01.json", 245, "SKM_NPC_healthGuy_02"): (
        "Принось <f cn=yellow>талон на харчі</f> - запрацює мій двір! "
        "Вони в <f cn=tik>Козотактика</f>, та де ж той хитрий звір?"
    ),
}

# Patterns indicating auditor mistakes / russisms / thinking-aloud leaks
THINKING_ALOUDS = re.compile(
    r"(?:^|\s)(?:Ні:|ой,\s*тобто|або краще:|варіант\s*2|перефразую:|зачекайте,)",
    re.IGNORECASE,
)
DOP_RUSSISM = re.compile(r"(?<![А-Яа-яІіЇїЄєҐґ])Доп\.", re.IGNORECASE)


def load_audit_json(path: Path) -> list[dict]:
    """Load all JSON object lists from an audit file, tolerating markdown fences and citations."""
    raw = path.read_text(encoding="utf-8")
    decoder = json.JSONDecoder()
    items: list[dict] = []
    pos = 0
    length = len(raw)
    while pos < length:
        nxt = raw.find("[", pos)
        if nxt == -1:
            break
        try:
            obj, end = decoder.raw_decode(raw, nxt)
        except json.JSONDecodeError:
            pos = nxt + 1
            continue
        if isinstance(obj, list) and all(isinstance(x, dict) and "id" in x for x in obj):
            items.extend(obj)
            pos = end
        else:
            pos = nxt + 1
    if not items:
        raise ValueError(f"{path}: no audit JSON patch list found")
    return items


def detect_kind(filename: str) -> str:
    if any(k in filename for k in ("dialogue", "skm", "plk", "spk", "kk", "def")):
        return "dialogue"
    if "speaker" in filename:
        return "speakers"
    if "credit" in filename:
        return "credits"
    return "menus"


def check_bad_proposed(entry: dict, proposed: str) -> str | None:
    eid = entry["id"]
    if eid == "language_german" and "deutsch" in proposed.lower():
        return "attempt to revert language_german to DEUTSCH"
    if DOP_RUSSISM.search(proposed):
        return "russism 'Доп.' in proposed_ukr"
    m = THINKING_ALOUDS.search(proposed)
    if m:
        return f"possible thinking-aloud leak ({m.group(0).strip()!r}) in proposed_ukr"
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Apply audited diffs to translations/<wave>.")
    parser.add_argument("diffs", nargs="*", help="Audit JSON file(s); defaults to work/audit/*.json")
    parser.add_argument("--wave", default="wave1", help="Target wave directory name under translations (e.g. wave2)")
    parser.add_argument("--all-waves", action="store_true", help="Resolve <wave>/<file> entries across all waves under translations")
    parser.add_argument("--wave-dir", default=None, help="Explicit path to target wave dir (overrides --wave)")
    parser.add_argument("--fonts-dir", default="work/release_build/global_vram/fonts", help="Dir with patched .fnt files")
    parser.add_argument("--glossary", default="glossary/GLOSSARY.md", help="Path to GLOSSARY.md")
    parser.add_argument("--budget-csv", default="glossary/ui_width_budget.csv", help="UI width budget CSV")
    parser.add_argument("--unpacked-dir", default="work/unpacked", help="Unpacked root for speaker cn codes")
    parser.add_argument("--dry-run", action="store_true", help="Report changes without writing files")
    args = parser.parse_args(argv)

    wave_dir = Path(args.wave_dir) if args.wave_dir else CHUNKS_ROOT / args.wave
    if args.diffs:
        diff_files = [Path(p) for p in args.diffs]
    else:
        diff_files = sorted(AUDIT_DIR.glob("*.json"))

    if not diff_files:
        print("No audit JSON files found.", file=sys.stderr)
        return 1

    # Load validator resources
    fonts_dir = Path(args.fonts_dir)
    ps_metrics = val.load_fnt_metrics(fonts_dir / "pressStart_8.fnt")
    b04_metrics = val.load_fnt_metrics(fonts_dir / "04b_03_10.fnt")
    speaker_cn = val.load_speaker_cn_codes(Path(args.unpacked_dir) / "global_free/dialogue/speakers.stb")
    stoplist = val.load_stoplist_from_glossary(Path(args.glossary))
    budgets = val.load_width_budgets(Path(args.budget_csv))
    budget_prefixes = sorted(budgets.keys(), key=len, reverse=True)

    # Load target chunk files once
    chunk_data: dict[str, list[dict]] = {}
    chunk_index: dict[str, dict[tuple[int, str], dict]] = {}
    if args.all_waves:
        for wdir in sorted(p for p in CHUNKS_ROOT.iterdir() if p.is_dir()):
            for fp in sorted(wdir.glob("*.json")):
                rel = f"{wdir.name}/{fp.name}"
                rows = json.loads(fp.read_text(encoding="utf-8"))
                chunk_data[rel] = rows
                chunk_index[rel] = {
                    (r.get("index", r.get("row")), r.get("id", f"row_{r.get('row', r.get('index', '?'))}")): r
                    for r in rows
                }
        target_label = str(CHUNKS_ROOT)
    else:
        for fp in sorted(wave_dir.glob("*.json")):
            rows = json.loads(fp.read_text(encoding="utf-8"))
            chunk_data[fp.name] = rows
            chunk_index[fp.name] = {
                (r.get("index", r.get("row")), r.get("id", f"row_{r.get('row', r.get('index', '?'))}")): r
                for r in rows
            }
        target_label = str(wave_dir)

    applied_by_file: dict[str, int] = defaultdict(int)
    skipped_by_file: dict[str, int] = defaultdict(int)
    conflicts_by_file: dict[str, int] = defaultdict(int)
    skipped: list[tuple[str, str]] = []
    conflicts: list[str] = []
    missing: list[str] = []
    overridden: list[str] = []
    prop_warnings: list[str] = []
    modified_files: set[str] = set()

    for df in diff_files:
        entries = load_audit_json(df)
        for entry in entries:
            fname = entry["file"]
            if fname not in chunk_index:
                norm_name = re.sub(r"_\d+(\.json)$", r"\1", fname)
                if norm_name in chunk_index:
                    fname = norm_name
            idx = entry["index"]
            eid = entry["id"]
            key = (fname, idx, eid)
            label = f"{fname} :: idx={idx} {eid}"

            if key in SKIP_KEYS:
                skipped.append((label, SKIP_KEYS[key]))
                skipped_by_file[fname] += 1
                continue

            if fname not in chunk_index:
                missing.append(f"{label} (file not found in {wave_dir})")
                skipped_by_file[fname] += 1
                continue

            row = chunk_index[fname].get((idx, eid))
            if row is None:
                missing.append(f"{label} (row not found)")
                skipped_by_file[fname] += 1
                continue

            expected_cur = entry["current_ukr"]
            actual_cur = row["ukr"]
            if actual_cur != expected_cur:
                conflicts.append(
                    f"{label} (current_ukr mismatch: actual={actual_cur!r}, expected={expected_cur!r})"
                )
                conflicts_by_file[fname] += 1
                continue

            new_ukr = OVERRIDES.get(key, entry["proposed_ukr"])
            if key in OVERRIDES:
                overridden.append(label)
            else:
                bad_reason = check_bad_proposed(entry, new_ukr)
                if bad_reason:
                    skipped.append((label, bad_reason))
                    skipped_by_file[fname] += 1
                    continue

            errs, warns = val.validate_entry(
                entry_id=eid,
                src=row.get("eng", ""),
                tgt=new_ukr,
                kind=detect_kind(fname),
                speaker_cn=speaker_cn,
                ps_metrics=ps_metrics,
                b04_metrics=b04_metrics,
                stoplist=stoplist,
                budgets=budgets,
                budget_prefixes=budget_prefixes,
            )
            if errs:
                skipped.append((label, f"validation ERROR: {'; '.join(errs)}"))
                skipped_by_file[fname] += 1
                continue
            for w in warns:
                prop_warnings.append(f"{label}: {w}")

            row["ukr"] = new_ukr
            applied_by_file[fname] += 1
            modified_files.add(fname)

    if not args.dry_run:
        for fname in sorted(modified_files):
            out_path = (CHUNKS_ROOT / fname) if args.all_waves else (wave_dir / fname)
            out_path.write_text(
                json.dumps(chunk_data[fname], ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )

    mode = "DRY-RUN" if args.dry_run else "APPLIED"
    print(f"=== apply_diff.py ({mode}, target={target_label}) ===")
    all_files = sorted(set(applied_by_file) | set(skipped_by_file) | set(conflicts_by_file))
    for fname in all_files:
        print(
            f"  {fname}: applied={applied_by_file[fname]}, "
            f"skipped={skipped_by_file[fname]}, conflicts={conflicts_by_file[fname]}"
        )
    print(
        f"Total: applied={sum(applied_by_file.values())}, "
        f"skipped={len(skipped) + len(missing)}, conflicts={len(conflicts)}"
    )

    if overridden:
        print(f"Overridden ({len(overridden)}):")
        for item in overridden:
            print(f"  [OVERRIDE] {item}")

    if skipped:
        print(f"Skipped ({len(skipped)}):")
        for label, reason in skipped:
            print(f"  [SKIP] {label} — {reason}")

    if conflicts:
        print(f"Conflicts ({len(conflicts)}):")
        for item in conflicts:
            print(f"  [CONFLICT] {item}")

    if missing:
        print(f"Missing ({len(missing)}):")
        for item in missing:
            print(f"  [MISSING] {item}")

    if prop_warnings:
        print(f"Proposed warnings ({len(prop_warnings)}):")
        for item in prop_warnings:
            print(f"  [WARN] {item}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
