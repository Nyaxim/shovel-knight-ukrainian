#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validator for Shovel Knight Ukrainian localization per glossary/style_guide_md.md & glossary/glossary_md.md."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from loc_tables import read_stb

# Reference regexes aligned with glossary/style_guide_md.md
PLACEHOLDER = re.compile(r"%%|%\d*(?:\.\d+)?(?:llu|[idsfl])|@[a-z]")
TOKEN = re.compile(r"\[!([A-Za-z_]+)\]")
TAG = re.compile(r"</?(?:f|s|w|b)\b[^>]*>")
BODYSWAP = re.compile(r"\[(?!!)[A-Za-z|]+\]")
AFTER_TOKEN = re.compile(r"\[![A-Za-z_]+\][А-Яа-яІіЇїЄєҐґ’]")
FORBIDDEN = re.compile(r"[«»„—…№\u02BC]")
ASCII_APOS_IN_CYR = re.compile(r"[А-Яа-яІіЇїЄєҐґ]'[А-Яа-яІіЇїЄєҐґ]")
RUS_LETTERS = re.compile(r"[ыэъёЫЭЪЁ]")
HOMOGLYPH_INNER = re.compile(r"[А-Яа-яІіЇїЄєҐґ][a-zA-Z][А-Яа-яІіЇїЄєҐґ]")
LATIN_CYR_MIX = re.compile(r"(?:[А-Яа-яІіЇїЄєҐґ][a-zA-Z]|[a-zA-Z][А-Яа-яІіЇїЄєҐґ])")

EXPECTED_TABLE_COUNTS = {
    "dialogue": 2923,
    "menus": 3162,
    "speakers": 226,
    "credits": 362,
}


def load_fnt_metrics(fnt_path: Path) -> dict[int, int]:
    """Return {char_id: xadvance} from an AngelCode .fnt file."""
    metrics: dict[int, int] = {}
    for line in fnt_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("char "):
            d = {m.group(1): int(m.group(2)) for m in re.finditer(r"(\w+)=([^\s]+)", line)}
            metrics[d["id"]] = d["xadvance"]
    return metrics


def load_speaker_cn_codes(speakers_stb: Path) -> set[str]:
    """Collect valid <f cn=...> codes from speakers.stb."""
    codes = {
        "sk", "shk", "plk", "kk", "spk", "bk", "en", "e", "mk", "prk", "tik", "trk", "pok",
        "mona", "tof", "onq", "jst", "curioPurple", "will", "migreen", "vgr", "red", "blue",
        "green", "yellow", "purple", "orange", "pink", "gray", "h1", "p1", "p2", "p%i", "bp%i",
        "boc", "csc", "pimple", "grv", "ctd", "doe", "spkp", "sp",
    }
    if speakers_stb.is_file():
        tbl = read_stb(speakers_stb)
        eng_col = tbl[0].index("English")
        for row in tbl[1:]:
            for m in re.finditer(r"<f cn=([^>\s]+)>", row[eng_col]):
                codes.add(m.group(1))
    return codes


def load_width_budgets(csv_path: Path) -> dict[str, int]:
    budgets: dict[str, int] = {}
    if not csv_path.is_file():
        return budgets
    with open(csv_path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            budgets[row["prefix"]] = int(row["eng_max_px"])
    return budgets


def load_stoplist_from_glossary(glossary_path: Path) -> list[tuple[str, re.Pattern[str]]]:
    """Parse §15 'Відхилені варіанти' table from glossary_md.md into stem-aware regexes."""
    text = glossary_path.read_text(encoding="utf-8")
    in_sec15 = False
    raw_terms: list[str] = []
    for line in text.splitlines():
        if line.startswith("## 15."):
            in_sec15 = True
            continue
        if in_sec15 and line.startswith("## "):
            break
        if in_sec15 and line.startswith("|") and not line.startswith("|---") and not line.startswith("| ENG"):
            parts = [p.strip() for p in line.strip("|").split("|")]
            if len(parts) >= 2:
                rejected_col = parts[1]
                for chunk in re.split(r"[,/]", rejected_col):
                    term = chunk.strip()
                    if term and not term.startswith("("):
                        raw_terms.append(term)

    patterns: list[tuple[str, re.Pattern[str]]] = []
    seen: set[str] = set()
    for term in raw_terms:
        low = term.lower()
        if low in seen:
            continue
        seen.add(low)
        # Convert inflectable noun/adj endings into stem regexes so declined forms are caught too
        words = low.split()
        if len(words) == 1 and len(words[0]) >= 5 and words[0][-1] in "аяоеиії":
            stem = re.escape(words[0][:-1])
            pat = re.compile(rf"(?<![А-Яа-яІіЇїЄєҐґ]){stem}[а-яіїєґ’]*(?![А-Яа-яІіЇїЄєҐґ])", re.IGNORECASE)
        elif len(words) == 1:
            pat = re.compile(rf"(?<![А-Яа-яІіЇїЄєҐґ]){re.escape(words[0])}[а-яіїєґ’]*(?![А-Яа-яІіЇїЄєҐґ])", re.IGNORECASE)
        else:
            # Multi-word rejected phrase: allow inflection on last word
            head = r"\s+".join(re.escape(w) for w in words[:-1])
            last = words[-1]
            last_stem = re.escape(last[:-1]) if len(last) >= 5 and last[-1] in "аяоеиії" else re.escape(last)
            pat = re.compile(rf"(?<![А-Яа-яІіЇїЄєҐґ]){head}\s+{last_stem}[а-яіїєґ’]*(?![А-Яа-яІіЇїЄєҐґ])", re.IGNORECASE)
        patterns.append((term, pat))
    return patterns


def check_tags(src: str, tgt: str, speaker_cn: set[str]) -> tuple[bool, str]:
    """Check tag preservation and [+1 <f cn=...>...</f> per removed [!X]] with strict parity."""
    s, t = Counter(TAG.findall(src)), Counter(TAG.findall(tgt))
    removed = sum((Counter(TOKEN.findall(src)) - Counter(TOKEN.findall(tgt))).values())
    missing = s - t
    if missing:
        return False, f"втрачено тег(и): {dict(missing)}"
    extra = t - s
    extra_open = {k: v for k, v in extra.items() if k.startswith("<f cn=")}
    extra_close = extra.get("</f>", 0)
    forbidden_extra = [k for k in extra if k not in extra_open and k != "</f>"]
    if forbidden_extra:
        return False, f"зайві теги: {forbidden_extra}"
    bad_codes = [k for k in extra_open if k[len("<f cn=") : -1] not in speaker_cn]
    if bad_codes:
        return False, f"невідомі коди cn: {bad_codes}"
    open_count = sum(extra_open.values())
    if open_count != extra_close:
        return False, f"порушена парність <f>: extra_open={open_count}, extra_close={extra_close}"
    if open_count > removed:
        return False, f"додано {open_count} <f>, але видалено лише {removed} [!X]"
    return True, ""


def strip_for_font_and_width(text: str) -> str:
    text = TAG.sub("", text)
    text = TOKEN.sub("X", text)
    return text


def validate_entry(
    *,
    entry_id: str,
    src: str,
    tgt: str,
    kind: str,
    speaker_cn: set[str],
    ps_metrics: dict[int, int],
    b04_metrics: dict[int, int],
    stoplist: list[tuple[str, re.Pattern[str]]],
    budgets: dict[str, int],
    budget_prefixes: list[str],
) -> tuple[list[str], list[str]]:
    """Validate a single entry. Returns (errors, warnings)."""
    errors: list[str] = []
    warnings: list[str] = []

    if not tgt:
        if src:
            errors.append("порожній переклад при непорожньому джерелі")
        return errors, warnings

    # 1. Tags
    ok_tags, tag_msg = check_tags(src, tgt, speaker_cn)
    if not ok_tags:
        errors.append(f"теги: {tag_msg}")

    # 2. Placeholders (exact set & order)
    if PLACEHOLDER.findall(src) != PLACEHOLDER.findall(tgt):
        errors.append(f"плейсхолдери: очікувано {PLACEHOLDER.findall(src)}, отримано {PLACEHOLDER.findall(tgt)}")

    # 3. Line breaks: no literal '\\n' double-escape, exact count of '\n'
    if "\\n" in tgt:
        errors.append("подвійне екранування \\\\n у тексті")
    if src.count("\n") != tgt.count("\n"):
        errors.append(f"кількість переносів \\n: у джерелі {src.count(chr(10))}, у перекладі {tgt.count(chr(10))}")

    # 4. Body Swap & token adjacency
    if kind == "dialogue" and BODYSWAP.search(tgt):
        errors.append(f"залишився Body Swap маркер: {BODYSWAP.findall(tgt)}")
    elif kind == "menus" and BODYSWAP.search(tgt):
        errors.append(f"залишився Body Swap маркер у меню: {BODYSWAP.findall(tgt)}")
    if AFTER_TOKEN.search(tgt):
        errors.append(f"кирилиця/апостроф одразу після [!X]: {AFTER_TOKEN.findall(tgt)}")

    # 5. Typography, Russian letters, Latin homoglyphs
    if FORBIDDEN.search(tgt):
        errors.append(f"заборонена типографіка: {FORBIDDEN.findall(tgt)}")
    if ASCII_APOS_IN_CYR.search(tgt):
        errors.append("ASCII-апостроф ' усередині кириличного слова (має бути ’ U+2019)")
    if RUS_LETTERS.search(tgt):
        errors.append(f"російські літери: {RUS_LETTERS.findall(tgt)}")
    if HOMOGLYPH_INNER.search(tgt):
        errors.append(f"латинський гомогліф усередині кириличного слова: {HOMOGLYPH_INNER.findall(tgt)}")
    # Check any token mixing Latin and Cyrillic (ignoring known hyphenated brands like amiibo-...)
    visible_no_tags = TAG.sub("", TOKEN.sub("", tgt))
    for word in re.split(r"[\s,.:;!?\"()]+", visible_no_tags):
        if "-" in word:
            parts = word.split("-")
        else:
            parts = [word]
        for part in parts:
            if LATIN_CYR_MIX.search(part):
                errors.append(f"змішані латиниця й кирилиця у слові: {part!r}")

    # 6. Font coverage (pressStart_8 and 04b_03_10)
    vis_chars = strip_for_font_and_width(tgt).replace("\n", "")
    miss_ps = sorted({ch for ch in vis_chars if ord(ch) not in ps_metrics})
    if miss_ps:
        errors.append(f"символи відсутні у pressStart_8.fnt: {miss_ps}")
    miss_04b = sorted({ch for ch in vis_chars if ord(ch) not in b04_metrics and ch not in {"©", "™"}})
    if miss_04b:
        errors.append(f"символи відсутні у 04b_03_10.fnt: {miss_04b}")

    # 7. Stop-list from glossary/glossary_md.md §15
    for term, pat in stoplist:
        if pat.search(visible_no_tags):
            # Exceptions synchronized with glossary/glossary_md.md §15:
            # - "Відьма" downgraded to WARNING (legitimately used for non-Enchantress NPCs,
            #   e.g. SKM_NPC_grandmaSwamp_07/08, SKM_NPC_barkeep_01, SKM_passersby_36)
            if term.lower() == "відьма":
                if "witch" not in src.lower():
                    warnings.append(f"стоп-лист §15 ({term}): знайдено у {visible_no_tags!r}")
                continue
            # - "Двобій" is forbidden only for the Showdown mode (up to 4 players), not 1v1 duels
            if term.lower() == "двобій":
                if "showdown" in src.lower():
                    errors.append(f"стоп-лист §15 ({term}): знайдено у {visible_no_tags!r}")
                else:
                    warnings.append(f"стоп-лист §15 ({term}): знайдено у {visible_no_tags!r}")
                continue
            # - "Регалія" allowed for Rodent Regalia ("Щурячі регалії")
            if term.lower() == "регалія" and "rodent regalia" in src.lower():
                continue
            errors.append(f"стоп-лист §15 ({term}): знайдено у {visible_no_tags!r}")

    # 8. UI width budget warning (non-blocking)
    if kind == "menus" and entry_id:
        max_line_px = max(
            (sum(ps_metrics.get(ord(ch), 8) for ch in line) for line in strip_for_font_and_width(tgt).split("\n")),
            default=0,
        )
        matched = next((p for p in budget_prefixes if entry_id.startswith(p)), None)
        if entry_id.startswith("hud_") and max_line_px > 64:
            warnings.append(f"HUD ширина {max_line_px}px > 64px")
        elif matched and max_line_px > budgets[matched]:
            warnings.append(f"ширина {max_line_px}px > {budgets[matched]}px ({matched}*)")

    return errors, warnings


def check_raw_table_counts(unpacked_dir: Path) -> list[str]:
    errs: list[str] = []
    checks = [
        ("dialogue", unpacked_dir / "loctext_global/loctext/dialogue.stm"),
        ("menus", unpacked_dir / "loctext_global/loctext/menus.stm"),
        ("speakers", unpacked_dir / "global_free/dialogue/speakers.stb"),
        ("credits", unpacked_dir / "credits_roll/menus/credits.stb"),
    ]
    for name, path in checks:
        if path.is_file():
            cnt = len(read_stb(path))
            if cnt != EXPECTED_TABLE_COUNTS[name]:
                errs.append(f"{name}: очікувано {EXPECTED_TABLE_COUNTS[name]} рядків, отримано {cnt}")
    return errs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Ukrainian translation JSON(s) per style_guide_md.md.")
    parser.add_argument("inputs", nargs="+", help="JSON file(s) or directory with chunks to validate")
    parser.add_argument("--kind", choices=("auto", "dialogue", "menus", "speakers", "credits"), default="auto")
    parser.add_argument("--fonts-dir", default="work/release_build/global_vram/fonts", help="Dir with patched .fnt files")
    parser.add_argument("--glossary", default="glossary/glossary_md.md", help="Path to glossary_md.md")
    parser.add_argument("--budget-csv", default="work/ui_width_budget.csv", help="UI width budget CSV")
    parser.add_argument("--unpacked-dir", default="work/unpacked", help="Unpacked root for table count checks")
    parser.add_argument("--allow-empty-ukr", action="store_true", help="Skip rows where ukr is empty")
    args = parser.parse_args(argv)

    table_errs = check_raw_table_counts(Path(args.unpacked_dir))
    if table_errs:
        for e in table_errs:
            print(f"[ERROR] table count: {e}", file=sys.stderr)
        return 1

    fonts_dir = Path(args.fonts_dir)
    ps_metrics = load_fnt_metrics(fonts_dir / "pressStart_8.fnt")
    b04_metrics = load_fnt_metrics(fonts_dir / "04b_03_10.fnt")
    speaker_cn = load_speaker_cn_codes(Path(args.unpacked_dir) / "global_free/dialogue/speakers.stb")
    stoplist = load_stoplist_from_glossary(Path(args.glossary))
    budgets = load_width_budgets(Path(args.budget_csv))
    budget_prefixes = sorted(budgets.keys(), key=len, reverse=True)

    files: list[Path] = []
    for inp in args.inputs:
        p = Path(inp)
        if p.is_dir():
            files.extend(sorted(p.rglob("*.json")))
        else:
            files.append(p)

    total_checked = 0
    total_errors = 0
    total_warnings = 0

    for fp in files:
        if fp.name == "manifest.json":
            continue
        data = json.loads(fp.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            continue
        kind = args.kind
        if kind == "auto":
            if "dialogue" in fp.name or "skm" in fp.name or "plk" in fp.name or "spk" in fp.name or "kk" in fp.name or "def" in fp.name:
                kind = "dialogue"
            elif "speaker" in fp.name:
                kind = "speakers"
            elif "credit" in fp.name:
                kind = "credits"
            else:
                kind = "menus"

        for item in data:
            src = item.get("eng", "")
            tgt = item.get("ukr", "")
            entry_id = item.get("id", f"row_{item.get('row', item.get('index', '?'))}")
            if args.allow_empty_ukr and tgt == "":
                continue
            total_checked += 1
            errs, warns = validate_entry(
                entry_id=entry_id,
                src=src,
                tgt=tgt,
                kind=kind,
                speaker_cn=speaker_cn,
                ps_metrics=ps_metrics,
                b04_metrics=b04_metrics,
                stoplist=stoplist,
                budgets=budgets,
                budget_prefixes=budget_prefixes,
            )
            for w in warns:
                total_warnings += 1
                print(f"[WARN] {fp.name} :: {entry_id}: {w}")
            for e in errs:
                total_errors += 1
                print(f"[ERROR] {fp.name} :: {entry_id}: {e}")

    print(f"Validation summary: checked={total_checked}, errors={total_errors}, warnings={total_warnings}, stoplist_rules={len(stoplist)}")
    return 1 if total_errors > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
