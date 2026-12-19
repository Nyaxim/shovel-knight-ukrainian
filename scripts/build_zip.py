#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Package all localized .pak files from work/dist/ into a release .zip archive with README.txt."""

from __future__ import annotations

import argparse
import hashlib
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

README_TEMPLATE = """Українська локалізація Shovel Knight: Treasure Trove (v{version})
================================================================

Короткий опис
-------------
Повна текстова та графічна локалізація Shovel Knight: Treasure Trove (PC / Steam):
- Усі 4 сюжетні кампанії: «Лопата надії», «Чума тіней», «Примара мук», «Король карт».
- Режим «Сутичка» (Showdown), карткова гра «Джаустус», подвиги (Feats), меню, спорядження, титри (6 354 рядки).
- Підтримка українських літер Ґ/ґ, Ї/ї, Є/є, І/і та апострофа ’ у всіх 3 робочих шрифтах.
- Локалізовані логотипи кампаній та «СУТИЧКА», підписи HUD (включно з кооперативом), «Кінець гри» та фінальні заставки «Кінець».

Сумісність
----------
Перевірено на PC (Steam). Оскільки змінюються лише файли `data/*.pak` без патчингу `.exe`, має працювати також у GOG / інших ПК-магазинах, на Steam Deck та Linux (Proton і нативно), але окремо там не тестувалося.

Встановлення
------------
1. Завантажте й розпакуйте теку `data` з архіву в корінь гри (`...\\Shovel Knight\\`) із заміною файлів. Перед цим можете зробити бекап за бажанням.
2. У грі оберіть: Options -> Language -> Українська (переклад замінює слот German, російську не чіпає).

Видалення / відкат
------------------
Запустіть перевірку цілісності файлів гри у Steam (або поверніть власний бекап).

Список змінених файлів ({count} .pak)
---------------------------------
{pak_list}
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build release .zip archive from work/dist/*.pak.")
    parser.add_argument("--version", default="1.0.0", help="Release version string (default: 1.0.0)")
    parser.add_argument("--src", default="work/dist", help="Directory containing built .pak files")
    parser.add_argument("--out-dir", default="work/release", help="Output directory for the .zip archive")
    args = parser.parse_args(argv)

    src_dir = Path(args.src)
    if not src_dir.is_dir():
        print(f"Error: source directory not found: {src_dir}", file=sys.stderr)
        return 1

    paks = sorted(src_dir.glob("*.pak"))
    if not paks:
        print(f"Error: no .pak files found in {src_dir}", file=sys.stderr)
        return 1

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_path = out_dir / f"ShovelKnight_TreasureTrove_UKR_v{args.version}.zip"
    if zip_path.exists():
        zip_path.unlink()

    readme_txt = README_TEMPLATE.format(
        version=args.version,
        count=len(paks),
        pak_list="\n".join(f"- {p.name}" for p in paks),
    )

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr("README.txt", readme_txt.encode("utf-8"))
        for p in paks:
            zf.write(p, arcname=f"data/{p.name}")

    with zipfile.ZipFile(zip_path, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            print(f"Error: corrupt entry in zip: {bad}", file=sys.stderr)
            return 1

    sha256 = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    size_mb = zip_path.stat().st_size / (1024 * 1024)
    print(f"Built:  {zip_path} ({zip_path.stat().st_size:,} B / {size_mb:.2f} MB, {len(paks)} .pak)")
    print(f"SHA256: {sha256}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
