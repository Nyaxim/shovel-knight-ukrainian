#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Clean, path-safe .pak repacker for Shovel Knight: Treasure Trove (byte-exact with original)."""

from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path

PAK_HEADER_SIZE = 24
ANB_HEADER_SIZE = 32
OFFSET_SIZE = 8


def align8(value: int) -> int:
    """Align an integer offset or size upward to an 8-byte boundary."""
    return (value + 7) & ~7


def pack_pak_dir(folder: str | Path, out_pak: str | Path | None = None) -> Path:
    """Pack an unpacked .pak directory (with metadata.json) into a .pak archive.

    Uses 8-byte alignment for file data chunks and null-terminated UTF-8 file names
    (align8(len(name_bytes) + 1)), matching original Steam .pak archives byte-for-byte.
    """
    folder_path = Path(folder).resolve()
    meta_path = folder_path / "metadata.json"
    if not meta_path.is_file():
        raise FileNotFoundError(f"metadata.json not found in {folder_path}")

    metadata: dict[str, dict[str, int]] = json.loads(meta_path.read_text(encoding="utf-8"))
    file_names = list(metadata.keys())
    file_count = len(file_names)

    # 1. Build data chunks (32-byte entry header + payload + 8-byte alignment padding)
    data_chunks: list[bytes] = []
    for rel_name in file_names:
        file_path = folder_path / rel_name
        payload = file_path.read_bytes()
        info = metadata[rel_name]
        entry_hdr = struct.pack(
            "<QQIIII",
            len(payload),
            0,
            info["filename_hash"],
            info["flags"],
            info["specials"],
            0,
        )
        assert len(entry_hdr) == ANB_HEADER_SIZE
        padded_len = align8(len(payload))
        pad = b"\x00" * (padded_len - len(payload))
        data_chunks.append(entry_hdr + payload + pad)

    # 2. Build header offset table
    table_bytes_size = OFFSET_SIZE * file_count
    header_offsets: list[int] = []
    cursor = PAK_HEADER_SIZE + table_bytes_size
    for chunk in data_chunks:
        header_offsets.append(cursor)
        cursor += len(chunk)

    file_name_table_offs = cursor

    # 3. Build name table offsets and padded UTF-8 name chunk
    name_offsets: list[int] = []
    name_chunks: list[bytes] = []
    name_cursor = file_name_table_offs + table_bytes_size
    for rel_name in file_names:
        encoded = rel_name.encode("utf-8") + b"\x00"
        padded_name_len = align8(len(encoded))
        name_offsets.append(name_cursor)
        name_chunks.append(encoded + b"\x00" * (padded_name_len - len(encoded)))
        name_cursor += padded_name_len

    # 4. Write output .pak
    if out_pak is None:
        out_path = folder_path.parent / f"{folder_path.name}.pak"
    else:
        out_path = Path(out_pak).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with open(out_path, "wb") as f:
        f.write(struct.pack("<IIQQ", 0, file_count, PAK_HEADER_SIZE, file_name_table_offs))
        if file_count:
            f.write(struct.pack(f"<{file_count}Q", *header_offsets))
        for chunk in data_chunks:
            f.write(chunk)
        if file_count:
            f.write(struct.pack(f"<{file_count}Q", *name_offsets))
        for nc in name_chunks:
            f.write(nc)

    return out_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Repack an unpacked Shovel Knight .pak folder.")
    parser.add_argument("folder", help="Path to unpacked folder containing metadata.json")
    parser.add_argument("--out", help="Optional output .pak path (default: <folder>.pak next to folder)")
    args = parser.parse_args(argv)

    out_path = pack_pak_dir(args.folder, args.out)
    print(f"Packed: {out_path} ({out_path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
