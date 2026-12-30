#!/usr/bin/env python3
"""
Unreal Engine .locres parser and writer (supports v0 Legacy, v1 Compact, v2 Optimized, v3 Optimized_CityHash64).
Preserves exact binary format, hashes, and namespace/key structure for lossless round-tripping.
"""
import struct
import json
import sys
from dataclasses import dataclass
from typing import Dict, List, Tuple

LOCRES_MAGIC = bytes([
    0x0E, 0x14, 0x74, 0x75, 0x67, 0x4A, 0x03, 0xFC,
    0x4A, 0x15, 0x90, 0x9D, 0xC3, 0x37, 0x7F, 0x1B,
])


def read_fstring(data: bytes, pos: int) -> Tuple[str, int]:
    length, = struct.unpack_from("<i", data, pos)
    pos += 4
    if length == 0:
        return "", pos
    if length < 0:
        nbytes = (-length) * 2
        s = data[pos:pos + nbytes].decode("utf-16le").rstrip("\x00")
        return s, pos + nbytes
    else:
        s = data[pos:pos + length].decode("ascii", errors="replace").rstrip("\x00")
        return s, pos + length


def write_fstring(s: str, force_utf16: bool = False) -> bytes:
    if not s:
        return struct.pack("<i", 1) + b"\x00"
    if not force_utf16 and all(ord(c) < 128 for c in s):
        enc = s.encode("ascii") + b"\x00"
        return struct.pack("<i", len(enc)) + enc
    else:
        enc = s.encode("utf-16le") + b"\x00\x00"
        return struct.pack("<i", -(len(enc) // 2)) + enc


@dataclass
class LocEntry:
    namespace: str
    namespace_hash: int
    key: str
    key_hash: int
    source_hash: int
    value: str


def parse_locres(path: str) -> dict:
    with open(path, "rb") as f:
        data = f.read()

    pos = 0
    if data[:16] == LOCRES_MAGIC:
        pos = 16
        version = data[pos]
        pos += 1
    else:
        version = 0

    if version >= 1:
        strings_offset, = struct.unpack_from("<q", data, pos)
        pos += 8
        # Parse localized string array
        spos = strings_offset
        str_count, = struct.unpack_from("<I", data, spos)
        spos += 4
        strings: List[Tuple[str, int]] = []
        for _ in range(str_count):
            s, spos = read_fstring(data, spos)
            if version >= 2:
                ref_count, = struct.unpack_from("<i", data, spos)
                spos += 4
            else:
                ref_count = 1
            strings.append((s, ref_count))
    else:
        strings = []

    if version >= 2:
        total_entries, = struct.unpack_from("<I", data, pos)
        pos += 4
    else:
        total_entries = None

    ns_count, = struct.unpack_from("<I", data, pos)
    pos += 4

    namespaces = []
    entry_count = 0
    for _ in range(ns_count):
        if version >= 2:
            ns_hash, = struct.unpack_from("<I", data, pos)
            pos += 4
        else:
            ns_hash = 0
        ns_name, pos = read_fstring(data, pos)
        k_count, = struct.unpack_from("<I", data, pos)
        pos += 4
        keys = []
        for _ in range(k_count):
            if version >= 2:
                k_hash, = struct.unpack_from("<I", data, pos)
                pos += 4
            else:
                k_hash = 0
            k_name, pos = read_fstring(data, pos)
            src_hash, = struct.unpack_from("<I", data, pos)
            pos += 4
            if version >= 1:
                str_idx, = struct.unpack_from("<i", data, pos)
                pos += 4
                val = strings[str_idx][0] if 0 <= str_idx < len(strings) else ""
            else:
                val, pos = read_fstring(data, pos)
            keys.append({
                "key": k_name,
                "key_hash": k_hash,
                "source_hash": src_hash,
                "value": val,
            })
            entry_count += 1
        namespaces.append({
            "namespace": ns_name,
            "namespace_hash": ns_hash,
            "keys": keys,
        })

    return {
        "version": version,
        "total_entries": entry_count,
        "unique_strings": len(strings),
        "namespaces": namespaces,
    }


def write_locres(doc: dict, out_path: str) -> None:
    """Writes a v2/v3 .locres preserving exact namespace/key hashes and deduplicating strings."""
    version = doc["version"]
    assert version in (1, 2, 3), f"Unsupported output locres version: {version}"

    # Build deduplicated string table with ref counts
    str_to_idx: Dict[str, int] = {}
    str_list: List[str] = []
    str_refs: List[int] = []

    def intern(s: str) -> int:
        if s in str_to_idx:
            idx = str_to_idx[s]
            str_refs[idx] += 1
            return idx
        idx = len(str_list)
        str_to_idx[s] = idx
        str_list.append(s)
        str_refs.append(1)
        return idx

    body = bytearray()
    total_entries = sum(len(ns["keys"]) for ns in doc["namespaces"])
    if version >= 2:
        body += struct.pack("<I", total_entries)
    body += struct.pack("<I", len(doc["namespaces"]))

    for ns in doc["namespaces"]:
        if version >= 2:
            body += struct.pack("<I", ns["namespace_hash"])
        body += write_fstring(ns["namespace"])
        body += struct.pack("<I", len(ns["keys"]))
        for k in ns["keys"]:
            if version >= 2:
                body += struct.pack("<I", k["key_hash"])
            body += write_fstring(k["key"])
            body += struct.pack("<I", k["source_hash"])
            idx = intern(k["value"])
            body += struct.pack("<i", idx)

    header_size = 16 + 1 + 8
    strings_offset = header_size + len(body)

    header = LOCRES_MAGIC + struct.pack("<B", version) + struct.pack("<q", strings_offset)

    str_sec = bytearray()
    str_sec += struct.pack("<I", len(str_list))
    for s, rc in zip(str_list, str_refs):
        str_sec += write_fstring(s)
        if version >= 2:
            str_sec += struct.pack("<i", rc)

    with open(out_path, "wb") as f:
        f.write(header)
        f.write(body)
        f.write(str_sec)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "dump":
        doc = parse_locres(sys.argv[2])
        with open(sys.argv[3], "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=2)
        print(f"Dumped v{doc['version']} locres: {len(doc['namespaces'])} namespaces, {doc['total_entries']} entries, {doc['unique_strings']} unique strings -> {sys.argv[3]}")
    elif mode == "build":
        with open(sys.argv[2], "r", encoding="utf-8") as f:
            doc = json.load(f)
        write_locres(doc, sys.argv[3])
        print(f"Built v{doc['version']} locres -> {sys.argv[3]}")
    elif mode == "stats":
        doc = parse_locres(sys.argv[2])
        print(f"Version: {doc['version']}, Namespaces: {len(doc['namespaces'])}, Entries: {doc['total_entries']}, UniqueStrings: {doc['unique_strings']}")
        top = sorted(doc["namespaces"], key=lambda n: -len(n["keys"]))[:25]
        for n in top:
            print(f"  {n['namespace'] or '<default>'}: {len(n['keys'])} keys")
