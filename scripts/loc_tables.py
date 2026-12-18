#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Utilities for reading and writing Shovel Knight .stl and .stb string tables."""

from __future__ import annotations

import struct
from pathlib import Path
from typing import Sequence


def align8(value: int) -> int:
    """Align an integer offset or size upward to an 8-byte boundary."""
    return (value + 7) & ~7


def read_stl(path: str | Path) -> tuple[int, int, int, list[list[str]]]:
    """Read an .stl file and return (magic, rows, cols, table_of_strings)."""
    data = Path(path).read_bytes()
    magic, rows, cols, table_offs = struct.unpack("<QIIQ", data[:24])
    ptrs = struct.unpack(f"<{rows * cols}Q", data[table_offs : table_offs + 8 * rows * cols])
    table: list[list[str]] = []
    for r in range(rows):
        row: list[str] = []
        for c in range(cols):
            off = ptrs[r * cols + c]
            if off == 0:
                row.append("")
            else:
                end = data.index(b"\x00", off)
                row.append(data[off:end].decode("utf-8"))
        table.append(row)
    return magic, rows, cols, table


def write_stl(path: str | Path, table: Sequence[Sequence[str]], magic: int = 0) -> None:
    """Write a 2D table of strings into Shovel Knight .stl binary format."""
    rows = len(table)
    cols = len(table[0]) if rows else 0
    header_size = 24
    ptr_table_size = 8 * rows * cols
    pool_start = header_size + ptr_table_size

    ptrs: list[int] = []
    pool_chunks: list[bytes] = []
    cursor = pool_start

    for row in table:
        if len(row) != cols:
            raise ValueError(f"Inconsistent column count: expected {cols}, got {len(row)}")
        for cell in row:
            if cell == "":
                ptrs.append(0)
            else:
                encoded = cell.encode("utf-8") + b"\x00"
                padded_len = align8(len(encoded))
                ptrs.append(cursor)
                pool_chunks.append(encoded + b"\x00" * (padded_len - len(encoded)))
                cursor += padded_len

    out = bytearray(struct.pack("<QIIQ", magic, rows, cols, header_size))
    out.extend(struct.pack(f"<{rows * cols}Q", *ptrs))
    for chunk in pool_chunks:
        out.extend(chunk)
    Path(path).write_bytes(bytes(out))


def read_stb(path: str | Path) -> list[list[str]]:
    """Read an .stb or .stm binary table into a 2D list of UTF-8 strings."""
    data = Path(path).read_bytes()
    _magic, rows, cols, _t1_offs, t2_offs = struct.unpack("<QIIQQ", data[:32])
    ptrs = struct.unpack(f"<{rows * cols}Q", data[t2_offs : t2_offs + 8 * rows * cols])
    table: list[list[str]] = []
    for r in range(rows):
        row: list[str] = []
        for c in range(cols):
            off = ptrs[r * cols + c]
            if off == 0:
                row.append("")
            else:
                end = data.index(b"\x00", off)
                row.append(data[off:end].decode("utf-8", errors="replace"))
        table.append(row)
    return table


def update_stb_column(
    src_path: str | Path,
    dst_path: str | Path,
    col_name: str,
    new_values: dict[int, str],
) -> None:
    """Update string values in a named column (rows 1..N-1) of an .stb file.

    Preserves t1, row-key hash table (col 0), and column-header hash table (row 0),
    rebuilding the UTF-8 string pool and shifting hash-section file offsets cleanly.
    """
    data = bytearray(Path(src_path).read_bytes())
    magic, rows, cols, t1_offs, t2_offs, pad1, n_hashes, hash_offs, pad2, n_buckets, bucket_offs = struct.unpack(
        "<QIIQQIIQIIQ", data[:64]
    )
    t2 = list(struct.unpack(f"<{rows * cols}Q", data[t2_offs : t2_offs + 8 * rows * cols]))

    def get_str(off: int) -> str:
        if off == 0:
            return ""
        end = data.index(b"\x00", off)
        return data[off:end].decode("utf-8")

    headers = [get_str(t2[c]) for c in range(cols)]
    if col_name not in headers:
        raise KeyError(f"Column {col_name!r} not found in {src_path}: {headers}")
    target_col = headers.index(col_name)

    # Rebuild string pool in exact cell order (row-major), updating target_col for rows >= 1.
    pool_start = t2_offs + 8 * rows * cols
    cursor = pool_start
    new_t2: list[int] = []
    pool_chunks: list[bytes] = []

    for r in range(rows):
        for c in range(cols):
            idx = r * cols + c
            if r >= 1 and c == target_col and r in new_values:
                val = new_values[r]
            else:
                val = get_str(t2[idx])

            if val == "":
                new_t2.append(0)
            else:
                encoded = val.encode("utf-8") + b"\x00"
                padded_len = align8(len(encoded))
                new_t2.append(cursor)
                pool_chunks.append(encoded + b"\x00" * (padded_len - len(encoded)))
                cursor += padded_len

    new_hash_offs = cursor
    delta = new_hash_offs - hash_offs
    new_bucket_offs = bucket_offs + delta

    # Copy hash_offs .. end and shift internal uint64 offset tables if delta != 0.
    tail = bytearray(data[hash_offs:])
    if delta != 0:
        rel_bucket_offs = bucket_offs - hash_offs
        for i in range(n_hashes):
            ptr = struct.unpack_from("<Q", tail, i * 8)[0]
            struct.pack_into("<Q", tail, i * 8, ptr + delta)
        for i in range(n_buckets):
            pos = rel_bucket_offs + i * 8
            ptr = struct.unpack_from("<Q", tail, pos)[0]
            struct.pack_into("<Q", tail, pos, ptr + delta)

    new_header = struct.pack(
        "<QIIQQIIQIIQ",
        magic,
        rows,
        cols,
        t1_offs,
        t2_offs,
        pad1,
        n_hashes,
        new_hash_offs,
        pad2,
        n_buckets,
        new_bucket_offs,
    )

    out = bytearray(new_header)
    out.extend(data[64:t2_offs])  # preserves alignment padding + t1
    out.extend(struct.pack(f"<{rows * cols}Q", *new_t2))
    for chunk in pool_chunks:
        out.extend(chunk)
    out.extend(tail)
    Path(dst_path).write_bytes(bytes(out))
