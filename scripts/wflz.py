#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pure-Python WFLZ codec and lossless ANB patcher (no extractor.exe required)."""

from __future__ import annotations

import base64
import struct
import sys
from pathlib import Path
from typing import Any

from PIL import Image

TOOLKIT_INC = Path(__file__).resolve().parent.parent / "tools" / "Shovel-Knight-Toolkit" / "include"
if str(TOOLKIT_INC) not in sys.path:
    sys.path.insert(0, str(TOOLKIT_INC))

from anbjson import ANBToJSON  # noqa: E402

NODE_TYPE_NAME = {
    0: "Node",
    1: "Texture",
    2: "Vertex",
    3: "Meta",
    4: "MetaScalar",
    5: "MetaPoint",
    6: "MetaAnchor",
    7: "MetaRect",
    8: "MetaString",
    9: "MetaTable",
    10: "Frame",
    11: "SequenceFrame",
    12: "Sequence",
    13: "Animation",
}

NODE_STRUCT_SIZE = {
    "Node": 24,
    "Texture": 24,
    "Vertex": 16,
    "MetaScalar": 8,
    "MetaPoint": 16,
    "MetaAnchor": 16,
    "MetaRect": 32,
    "MetaString": 16,
    "MetaTable": 8,
    "Frame": 16,
    "SequenceFrame": 8,
    "Sequence": 8,
    "Animation": 24,
}


def align(v: int, m: int) -> int:
    mask = m - 1
    return (v + mask) & ~mask


def decompress_wflz(data: bytes) -> bytes:
    """Decompress a WayForward WFLZ blob (little-endian, min-match=4)."""
    magic, _comp_size, decomp_size = struct.unpack_from("<4sII", data, 0)
    if magic != b"WFLZ":
        raise ValueError(f"Bad WFLZ magic: {magic!r}")
    pos = 12
    out = bytearray()
    n_data = len(data)
    while pos + 4 <= n_data:
        dist, mlen, nlit = struct.unpack_from("<HBB", data, pos)
        pos += 4
        if dist == 0 and mlen == 0 and nlit == 0:
            break
        if dist > 0:
            start = len(out) - dist
            if start < 0:
                raise ValueError(f"WFLZ bad back-ref dist={dist} at out={len(out)}")
            for k in range(mlen + 4):
                out.append(out[start + k])
        if nlit:
            out.extend(data[pos : pos + nlit])
            pos += nlit
        if len(out) >= decomp_size:
            break
    if len(out) != decomp_size:
        raise ValueError(f"WFLZ size mismatch: got {len(out)}, expected {decomp_size}")
    return bytes(out)


def compress_wflz(raw: bytes) -> bytes:
    """Compress raw bytes into a valid WFLZ stream readable by Shovel Knight.

    Uses a fast 4-byte hash table (LZ77, window 65535, min match 4, max match 259).
    Matches exact format verified against original Steam .anb assets:
      header: <4sII ('WFLZ', payload_len_incl_eof - 4, decomp_len)
      tokens: <HBB (dist, match_len - 4, num_literals) + literal_bytes
      eof:    b'\\x00\\x00\\x00\\x00'
    """
    n = len(raw)
    if n == 0:
        return struct.pack("<4sII4s", b"WFLZ", 0, 0, b"\x00\x00\x00\x00")

    body = bytearray()
    head: dict[bytes, int] = {}
    lit_start = 0
    i = 0

    def emit_literals(start: int, end: int) -> None:
        pos = start
        while pos < end:
            chunk = min(255, end - pos)
            body.extend(struct.pack("<HBB", 0, 0, chunk))
            body.extend(raw[pos : pos + chunk])
            pos += chunk

    # Keep small pending literal prefix (up to 255) merged into match token when possible
    while i <= n - 4:
        key = raw[i : i + 4]
        prev = head.get(key)
        head[key] = i

        if prev is not None and 0 < (i - prev) <= 65535:
            dist = i - prev
            # Extend match up to 259 bytes (supports overlapping RLE copies)
            max_len = min(259, n - i)
            mlen = 4
            while mlen < max_len and raw[prev + mlen] == raw[i + mlen]:
                mlen += 1

            # Emit any literals before this match
            if i > lit_start:
                emit_literals(lit_start, i)

            # Update hash entries for intermediate bytes sparingly for speed
            # Emit match token with 0 trailing literals (next literals handled cleanly)
            body.extend(struct.pack("<HBB", dist, mlen - 4, 0))
            end_m = i + mlen
            if mlen <= 16:
                for j in range(i + 1, min(end_m, n - 3)):
                    head[raw[j : j + 4]] = j
            elif end_m - 1 <= n - 4:
                head[raw[end_m - 1 : end_m + 3]] = end_m - 1
            i = end_m
            lit_start = i
        else:
            i += 1

    if n > lit_start:
        emit_literals(lit_start, n)

    # EOF terminator (matches original Steam assets where comp_size == len(body) == total - 16)
    comp_size = len(body)
    body.extend(b"\x00\x00\x00\x00")
    return struct.pack("<4sII", b"WFLZ", comp_size, n) + bytes(body)


def get_nodes(node_type: int, node: dict[str, Any], out: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    if out is None:
        out = []
    if node["type"] == node_type:
        out.append(node)
    for child in node["children"]:
        get_nodes(node_type, child, out)
    return out


def frame_atlas_image(frame_node: dict[str, Any]) -> Image.Image | None:
    tex = [c for c in frame_node["children"] if c["type"] == 1][0]["body"]
    w, h = int(tex["width"]), int(tex["height"])
    if w == 0 or h == 0:
        return None
    raw = decompress_wflz(base64.b64decode(tex["wflz"]["body"]))
    return Image.frombytes("RGBA", (w, h), raw, "raw")


def reassemble_frame(frame_node: dict[str, Any], atlas: Image.Image | None = None) -> Image.Image | None:
    if atlas is None:
        atlas = frame_atlas_image(frame_node)
    if atlas is None:
        return None
    v_nodes = [c for c in frame_node["children"] if c["type"] == 2]
    if not v_nodes:
        return atlas
    pieces = [p for p in v_nodes[0]["body"]["pieces"] if p["width"] > 0 and p["height"] > 0]
    if not pieces:
        return atlas
    min_x = int(min(p["posX"] for p in pieces))
    min_y = int(min(p["posY"] for p in pieces))
    max_x = int(max(p["posX"] + p["width"] for p in pieces))
    max_y = int(max(p["posY"] + p["height"] for p in pieces))
    out = Image.new("RGBA", (max(1, max_x - min_x), max(1, max_y - min_y)), (0, 0, 0, 0))
    for p in pieces:
        if p["width"] <= 1 and p["height"] <= 1:
            continue
        crop = atlas.crop((p["texX"], p["texY"], p["texX"] + p["width"], p["texY"] + p["height"]))
        out.alpha_composite(crop, (int(p["posX"]) - min_x, int(p["posY"]) - min_y))
    return out


def set_frame_image(
    frame_node: dict[str, Any],
    atlas: Image.Image,
    pieces: list[dict[str, Any]] | None = None,
    *,
    update_bounds: bool = False,
    pos_origin: tuple[float, float] | None = None,
) -> None:
    """Replace a frame's atlas RGBA image (and optionally vertex pieces & frame bounds)."""
    rgba = atlas.convert("RGBA")
    tex = [c for c in frame_node["children"] if c["type"] == 1][0]
    vert = [c for c in frame_node["children"] if c["type"] == 2][0]

    w, h = rgba.size
    wflz_bytes = compress_wflz(rgba.tobytes("raw", "RGBA"))
    tex["body"]["width"] = w
    tex["body"]["height"] = h
    tex["body"]["wflz"]["size"] = len(wflz_bytes)
    tex["body"]["wflz"]["body"] = base64.b64encode(wflz_bytes).decode("ascii")

    if pieces is not None:
        vert["body"]["pieces"] = pieces
        vert["body"]["num_verts"] = len(pieces)
        vert["body"]["hash_size"] = 16 * len(pieces)
    elif pos_origin is not None:
        px0, py0 = pos_origin
        n_verts = int(vert["body"]["num_verts"])
        new_pieces = [{"posX": float(px0), "posY": float(py0), "texX": 0, "texY": 0, "width": w, "height": h}]
        for _ in range(max(0, n_verts - 1)):
            new_pieces.append({"posX": 0.0, "posY": 0.0, "texX": 0, "texY": 0, "width": 1, "height": 1})
        vert["body"]["pieces"] = new_pieces

    if update_bounds:
        active = [p for p in vert["body"]["pieces"] if p["width"] > 1 or p["height"] > 1] or vert["body"]["pieces"]
        if active:
            frame_node["body"]["minx"] = float(min(p["posX"] for p in active)) / 10.0
            frame_node["body"]["maxx"] = float(max(p["posX"] + p["width"] for p in active)) / 10.0
            frame_node["body"]["miny"] = float(min(p["posY"] for p in active)) / 10.0
            frame_node["body"]["maxy"] = float(max(p["posY"] + p["height"] for p in active)) / 10.0


def load_anb(path: Path | str) -> dict[str, Any]:
    return ANBToJSON(str(path)).metadata


def save_anb(metadata: dict[str, Any], out_path: Path | str) -> Path:
    """Serialize an ANB metadata dict back to a binary .anb file without extractor.exe."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    # Fresh mutable state per call (no global TraversedNodes leak!)
    traversed: dict[str, int] = {}
    hash_chunk = bytearray()
    main_body_node_size = 0
    hash_chunk_size = 0
    previous_wflz_size = 0

    def calc_sizes(node: dict[str, Any]) -> None:
        nonlocal main_body_node_size, hash_chunk_size
        ntype = NODE_TYPE_NAME[node["type"]]
        main_body_node_size += NODE_STRUCT_SIZE[ntype] + 16 + 8 * node["num_children"]
        if "hash_size" in node["body"] and ntype != "Vertex":
            hs = node["body"]["hash_size"]
            hash_chunk_size += 8 + align(hs, 8)
        if "string_size" in node["body"]:
            ss = node["body"]["string_size"]
            hash_chunk_size += 8 + align(ss, 8)
        for child in node["children"]:
            calc_sizes(child)

    def build_vertex_chunk(vertex: dict[str, Any]) -> bytes:
        buf = bytearray(struct.pack("<II", vertex["body"]["hash_flag"], vertex["body"]["hash_size"]))
        for piece in vertex["body"]["pieces"]:
            buf.extend(
                struct.pack(
                    "<ffHHHH",
                    float(piece["posX"]),
                    float(piece["posY"]),
                    int(piece["texX"]),
                    int(piece["texY"]),
                    int(piece["width"]),
                    int(piece["height"]),
                )
            )
        return bytes(buf)

    # Pre-encode every frame's wflz + padding + vertex payload in exact tree order
    root = metadata["Node"]
    frames = get_nodes(10, root, [])
    frame_blobs: dict[int, bytes] = {}
    for fr in frames:
        tex = [c for c in fr["children"] if c["type"] == 1][0]
        vert = [c for c in fr["children"] if c["type"] == 2][0]
        raw_wflz = base64.b64decode(tex["body"]["wflz"]["body"])
        pad_len = align(len(raw_wflz), 8) - len(raw_wflz)
        vert_chunk = build_vertex_chunk(vert)
        frame_blobs[id(tex)] = raw_wflz + (b"\x00" * pad_len) + vert_chunk
        tex["body"]["wflz"]["size"] = len(raw_wflz)

    # Wait: match original ANBPack layout: root header is written separately, then traverse(children[0], root)
    calc_sizes(root)

    with out.open("wb") as f:
        header = metadata["file_header"]
        f.write(b"YCSN")
        f.write(struct.pack("<IIIQ", header["fixup"], header["version"], header["pad1"], header["pad2"]))
        f.write(struct.pack("<IIQ", root["type"], root["num_children"], root["child_pointer"]))

        def write_node(node: dict[str, Any], parent: dict[str, Any]) -> None:
            nonlocal previous_wflz_size
            ntype = NODE_TYPE_NAME[node["type"]]
            node["_out_offset"] = f.tell()
            body = bytearray(struct.pack("<IIQ", node["type"], node["num_children"], node["child_pointer"]))

            if ntype == "Texture":
                body.extend(
                    struct.pack(
                        "<IIII",
                        node["body"]["width"],
                        node["body"]["height"],
                        node["body"]["flags"],
                        node["body"]["padding"],
                    )
                )
                data_offset = main_body_node_size + hash_chunk_size + previous_wflz_size
                body.extend(struct.pack("<Q", data_offset))
            elif ntype == "Vertex":
                body.extend(struct.pack("<II", node["body"]["num_verts"], node["body"]["flags"]))
                p_tex = [c for c in parent["children"] if c["type"] == 1][0]
                blob = frame_blobs[id(p_tex)]
                previous_wflz_size += len(blob) + 8
                vert_offset = 8 + 16 * node["body"]["num_verts"]
                data_offset = main_body_node_size + hash_chunk_size + (previous_wflz_size - vert_offset)
                body.extend(struct.pack("<Q", data_offset))
            elif ntype == "MetaPoint":
                body.extend(struct.pack("<fffI", node["body"]["x"], node["body"]["y"], node["body"]["z"], node["body"]["padding"]))
            elif ntype == "MetaAnchor":
                body.extend(struct.pack("<ffff", node["body"]["x"], node["body"]["y"], node["body"]["z"], node["body"]["angle"]))
            elif ntype == "MetaRect":
                body.extend(
                    struct.pack(
                        "<fffffffI",
                        node["body"]["centerx"],
                        node["body"]["centery"],
                        node["body"]["centerz"],
                        node["body"]["extentsx"],
                        node["body"]["extentsy"],
                        node["body"]["extentsz"],
                        node["body"]["anglex"],
                        node["body"]["padding"],
                    )
                )
            elif ntype == "MetaString":
                body.extend(struct.pack("<II", node["body"]["str_length"], node["body"]["padding"]))
                h_off = main_body_node_size + len(hash_chunk)
                body.extend(struct.pack("<Q", h_off))
                hash_chunk.extend(struct.pack("<II", node["body"]["string_flag"], node["body"]["string_size"]))
                s_bytes = node["body"]["string"].encode("utf-8")
                hash_chunk.extend(s_bytes + b"\x00" * (align(node["body"]["string_size"], 8) - node["body"]["string_size"]))
            elif ntype == "MetaTable":
                if node["body"]["hashname_pointer"] != 0:
                    h_off = main_body_node_size + len(hash_chunk)
                    body.extend(struct.pack("<Q", h_off))
                    hash_chunk.extend(struct.pack("<II", node["body"]["hash_flag"], node["body"]["hash_size"]))
                    h_bytes = base64.b64decode(node["body"]["hash"])
                    hash_chunk.extend(h_bytes + b"\x00" * (align(len(h_bytes), 8) - len(h_bytes)))
                else:
                    body.extend(b"\x00" * 8)
            elif ntype == "SequenceFrame":
                body.extend(struct.pack("<If", node["body"]["frame"], node["body"]["delay"]))
            elif ntype == "Sequence":
                body.extend(struct.pack("<II", node["body"]["hash_name"], node["body"]["frame_count"]))
            elif ntype == "Animation":
                body.extend(
                    struct.pack(
                        "<IIIIQ",
                        node["body"]["sequence_count"],
                        node["body"]["frame_count"],
                        node["body"]["single_texture"],
                        node["body"]["palette_index"],
                        main_body_node_size,
                    )
                )
                hash_chunk.extend(struct.pack("<II", node["body"]["hash_flag"], node["body"]["hash_size"]))
                h_bytes = base64.b64decode(node["body"]["hash"])
                hash_chunk.extend(h_bytes + b"\x00" * (align(len(h_bytes), 8) - len(h_bytes)))
            elif ntype == "Frame":
                body.extend(struct.pack("<ffff", node["body"]["minx"], node["body"]["maxx"], node["body"]["miny"], node["body"]["maxy"]))
            elif ntype == "MetaScalar":
                body.extend(struct.pack("<Q", node["body"]["unk"]))

            f.write(body)

            pname = NODE_TYPE_NAME[parent["type"]]
            traversed[pname] = traversed.get(pname, 0) + 1
            if traversed[pname] >= parent["num_children"]:
                traversed[pname] = 0
                for child in parent["children"]:
                    f.write(struct.pack("<Q", child["_out_offset"]))

            for child in node["children"]:
                write_node(child, node)

        write_node(root["children"][0], root)
        f.write(hash_chunk)

        for tex in get_nodes(1, root["children"][0], []):
            blob = frame_blobs[id(tex)]
            f.write(struct.pack("<II", tex["body"]["wflz"]["flag"], tex["body"]["wflz"]["size"]))
            f.write(blob)

    return out
