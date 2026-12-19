#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Shared safety checks and SHA-256 verified file transfer helpers for deploy/restore."""

from __future__ import annotations

import hashlib
import shutil
import subprocess
from pathlib import Path

DEFAULT_GAME_DIR = r"D:\SteamLibrary\steamapps\common\Shovel Knight\data"
DEFAULT_BACKUP_DIR = "backup_pak"
DEFAULT_SRC_DIR = "work/dist"
TARGET_PAK_FILES = (
    "loctext_deu.pak",
    "global_free.pak",
    "credits_roll.pak",
    "global_vram.pak",
)
OPTIONAL_PAK_FILES = (
    "loctext_eng.pak",
    "global.pak",
    "plaguePlayerObj.pak",
    "specterPlayerCampaign.pak",
    "kingPlayerCampaign.pak",
    "battle_gameover.pak",
    "dream_sequence_end.pak",
    "dream_sequence_end_specter.pak",
    "credits_pridemoorPost_king.pak",
)


def sha256_file(path: Path) -> str:
    """Compute SHA-256 hex digest of a file in chunks."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def ensure_game_not_running(exe_name: str = "ShovelKnight.exe") -> None:
    """Abort if ShovelKnight.exe is currently running (checked via tasklist)."""
    proc = subprocess.run(
        ["tasklist", "/FI", f"IMAGENAME eq {exe_name}", "/NH"],
        capture_output=True,
        text=True,
        timeout=10,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Failed to run tasklist (rc={proc.returncode}): {proc.stderr.strip()}")
    if exe_name.lower() in proc.stdout.lower():
        raise RuntimeError(f"Process {exe_name} is currently running! Close the game before deploying or restoring.")


def copy_and_verify(
    pairs: list[tuple[Path, Path]],
    dry_run: bool = False,
    action_label: str = "Copy",
) -> None:
    """Copy each (src, dst) pair or preview in dry-run mode, verifying SHA-256 after write."""
    for src, dst in pairs:
        src_hash = sha256_file(src)
        if dry_run:
            print(f"[DRY-RUN] {action_label}: {src} -> {dst} (sha256={src_hash})")
            continue
        shutil.copy2(src, dst)
        dst_hash = sha256_file(dst)
        if dst_hash != src_hash:
            raise RuntimeError(f"SHA-256 mismatch after copying to {dst}: expected {src_hash}, got {dst_hash}")
        print(f"[OK] {action_label}: {dst.name} ({dst.stat().st_size} B, sha256={dst_hash})")
