#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Safely deploy localized .pak files (deu slot + optional loctext_eng.pak) to Steam folder."""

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
    DEFAULT_SRC_DIR,
    OPTIONAL_PAK_FILES,
    TARGET_PAK_FILES,
    copy_and_verify,
    ensure_game_not_running,
    sha256_file,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Deploy smoke/localized .pak files to Steam game folder.")
    parser.add_argument("--src", default=DEFAULT_SRC_DIR, help="Source dir with built .pak files")
    parser.add_argument("--game-dir", default=DEFAULT_GAME_DIR, help="Steam game data/ directory")
    parser.add_argument("--backup-dir", default=DEFAULT_BACKUP_DIR, help="Original clean .pak backup dir")
    parser.add_argument("--force", action="store_true", help="Allow overwrite if game-dir files differ from backup")
    parser.add_argument("--dry-run", action="store_true", help="Validate everything without modifying game-dir")
    args = parser.parse_args(argv)

    ensure_game_not_running()

    src_dir = Path(args.src)
    game_dir = Path(args.game_dir)
    backup_dir = Path(args.backup_dir)

    for d_label, d_path in (("--src", src_dir), ("--game-dir", game_dir), ("--backup-dir", backup_dir)):
        if not d_path.is_dir():
            print(f"Error: {d_label} directory does not exist: {d_path}", file=sys.stderr)
            return 1

    active_files = list(TARGET_PAK_FILES)
    for opt in OPTIONAL_PAK_FILES:
        if (src_dir / opt).is_file():
            active_files.append(opt)

    pairs: list[tuple[Path, Path]] = []
    for name in active_files:
        src_file = src_dir / name
        bak_file = backup_dir / name
        game_file = game_dir / name

        if not src_file.is_file():
            print(f"Error: missing built file: {src_file}", file=sys.stderr)
            return 1
        if not bak_file.is_file():
            print(f"Error: missing backup file: {bak_file}", file=sys.stderr)
            return 1
        if not game_file.is_file():
            print(f"Error: missing target game file: {game_file}", file=sys.stderr)
            return 1

        bak_hash = sha256_file(bak_file)
        game_hash = sha256_file(game_file)
        if game_hash != bak_hash:
            msg = (
                f"Warning: {game_file} differs from backup {bak_file}\n"
                f"  game sha256:   {game_hash}\n"
                f"  backup sha256: {bak_hash}"
            )
            if not args.force:
                print(msg + "\nAborting (pass --force to overwrite).", file=sys.stderr)
                return 2
            print(msg + "\nProceeding due to --force.")

        pairs.append((src_file, game_file))

    copy_and_verify(pairs, dry_run=args.dry_run, action_label="Deploy")
    return 0


if __name__ == "__main__":
    sys.exit(main())
