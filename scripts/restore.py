#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Safely restore original .pak files from ./backup_pak/ to the Steam game folder."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from deploy_common import (
    DEFAULT_BACKUP_DIR,
    DEFAULT_GAME_DIR,
    OPTIONAL_PAK_FILES,
    TARGET_PAK_FILES,
    copy_and_verify,
    ensure_game_not_running,
    sha256_file,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Restore clean backup .pak files to Steam game folder.")
    parser.add_argument("--game-dir", default=DEFAULT_GAME_DIR, help="Steam game data/ directory")
    parser.add_argument("--backup-dir", default=DEFAULT_BACKUP_DIR, help="Original clean .pak backup dir")
    parser.add_argument("--dry-run", action="store_true", help="Validate everything without modifying game-dir")
    args = parser.parse_args(argv)

    ensure_game_not_running()

    game_dir = Path(args.game_dir)
    backup_dir = Path(args.backup_dir)

    for d_label, d_path in (("--game-dir", game_dir), ("--backup-dir", backup_dir)):
        if not d_path.is_dir():
            print(f"Error: {d_label} directory does not exist: {d_path}", file=sys.stderr)
            return 1

    pairs: list[tuple[Path, Path]] = []
    for name in TARGET_PAK_FILES:
        bak_file = backup_dir / name
        game_file = game_dir / name
        if not bak_file.is_file():
            print(f"Error: missing backup file: {bak_file}", file=sys.stderr)
            return 1
        status = "same" if (game_file.is_file() and sha256_file(game_file) == sha256_file(bak_file)) else "modified/missing"
        print(f"Check {name}: game copy is {status}")
        pairs.append((bak_file, game_file))

    for opt in OPTIONAL_PAK_FILES:
        bak_file = backup_dir / opt
        game_file = game_dir / opt
        if bak_file.is_file() and game_file.is_file() and sha256_file(game_file) != sha256_file(bak_file):
            print(f"Check {opt}: game copy is modified -> will restore")
            pairs.append((bak_file, game_file))

    copy_and_verify(pairs, dry_run=args.dry_run, action_label="Restore")
    return 0


if __name__ == "__main__":
    sys.exit(main())
