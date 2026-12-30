#!/usr/bin/env python3
"""
Parse Wwise v150 (.bnk) event banks to map Chapter 1 VO_EKO_M01_* lines
to exact Media/French/<XX>/<ID>.wem (and Media/English(US)/<XX>/<ID>.wem) paths.
"""
import json
import os
import struct
import glob

BASE = r"C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod"
EV_FR = os.path.join(BASE, "work", "extracted", "Towers", "Content", "WWiseAudio", "Event", "French")
EV_EN = os.path.join(BASE, "work", "extracted", "Towers", "Content", "WWiseAudio", "Event", "English(US)")
MANIFEST_IN = os.path.join(BASE, "work", "ch1_voice_manifest.json")
OUT_MAP = os.path.join(BASE, "work", "ch1_wwise_wem_map.json")


def fnv1_32(name: str) -> int:
    """Standard Wwise FNV-1 32-bit hash (lowercase ASCII)."""
    h = 2166136261
    for b in name.lower().encode("ascii"):
        h = (h * 16777619) & 0xFFFFFFFF
        h ^= b
    return h


def parse_bnk_wem_ids(bnk_path: str):
    """Extract media/source IDs from DIDX and HIRC Sound (type=2) chunks in Wwise v150 BNK."""
    with open(bnk_path, "rb") as f:
        data = f.read()
    pos = 0
    didx_ids = []
    hirc_source_ids = []
    version = None
    bank_id = None
    while pos + 8 <= len(data):
        tag = data[pos:pos + 4]
        size, = struct.unpack_from("<I", data, pos + 4)
        body = data[pos + 8:pos + 8 + size]
        if tag == b"BKHD" and size >= 8:
            version, bank_id = struct.unpack_from("<II", body, 0)
        elif tag == b"DIDX":
            for i in range(0, size, 12):
                mid, off, length = struct.unpack_from("<III", body, i)
                didx_ids.append((mid, length))
        elif tag == b"HIRC" and size >= 4:
            count, = struct.unpack_from("<I", body, 0)
            hp = 4
            for _ in range(count):
                if hp + 5 > len(body):
                    break
                obj_type = body[hp]
                obj_len, = struct.unpack_from("<I", body, hp + 1)
                obj_body = body[hp + 5:hp + 5 + obj_len]
                # Type 2 = AkSound (CAkSound)
                # In Wwise v150: sid(4), pluginID(4), streamType(1), sourceID(4), inMemoryMediaSize(4)
                if obj_type == 2 and len(obj_body) >= 17:
                    sid, plugin_id, stream_type, source_id, mem_size = struct.unpack_from("<IIBII", obj_body, 0)
                    hirc_source_ids.append({
                        "sound_id": sid,
                        "plugin_id": plugin_id,
                        "stream_type": stream_type,  # 0=embedded, 1=prefetch, 2=streaming
                        "source_id": source_id,
                        "mem_size": mem_size,
                    })
                hp += 5 + obj_len
        pos += 8 + size
    return {
        "version": version,
        "bank_id": bank_id,
        "didx_ids": didx_ids,
        "sounds": hirc_source_ids,
    }


def main():
    # First inspect the actual filenames in Event/French
    fr_files = glob.glob(os.path.join(EV_FR, "**", "*.bnk"), recursive=True)
    print(f"Found {len(fr_files)} French event BNK files.")
    sample_names = [os.path.basename(p) for p in sorted(fr_files)[:10]]
    print("Sample filenames:", sample_names)

    # Index all French BNKs by lowercase stem (plain text event name!)
    fr_by_stem = {}
    for p in fr_files:
        stem = os.path.splitext(os.path.basename(p))[0]
        fr_by_stem[stem.lower()] = (stem, p)

    with open(MANIFEST_IN, encoding="utf-8") as f:
        manifest = json.load(f)

    matched = 0
    total_wems = 0
    results = []
    for item in manifest:
        key = item["key"]
        candidates = [
            f"Play_{key}_Female",
            f"Play_{key}_Male",
            f"Play_{key}",
            key,
        ]
        # Special case for intro video
        if key == "SUB_ADVERT_Alta_00_GameIntro_Opening":
            candidates += ["Play_VID_Alta_00_GameIntro", "Play_Alta_00_GameIntro"]

        matched_banks = []
        seen_paths = set()
        for c in candidates:
            cl = c.lower()
            if cl in fr_by_stem:
                stem, bnk_path = fr_by_stem[cl]
                if bnk_path in seen_paths:
                    continue
                seen_paths.add(bnk_path)
                info = parse_bnk_wem_ids(bnk_path)
                for s in info["sounds"]:
                    wid = str(s["source_id"])
                    wpath = f"Towers/Content/WWiseAudio/Media/French/{wid[:2]}/{wid}.wem"
                    matched_banks.append({
                        "event_name": stem,
                        "bnk_file": os.path.relpath(bnk_path, os.path.join(BASE, "work", "extracted")),
                        "source_id": s["source_id"],
                        "stream_type": s["stream_type"],
                        "plugin_id": s["plugin_id"],
                        "target_wem_path": wpath,
                    })
                    total_wems += 1

        if matched_banks:
            matched += 1
        results.append({
            "key": key,
            "speaker": item["speaker"],
            "fa_text": item["fa_text"],
            "wav_48k": item["wav_48k"],
            "duration_sec": item["duration_sec"],
            "matched_targets": matched_banks,
        })

    print(f"\nMatched {matched}/{len(manifest)} Chapter 1 VO keys -> {total_wems} exact French .wem targets!")
    for r in results:
        tlist = [f"{t['event_name']} -> {t['source_id']}.wem" for t in r["matched_targets"]]
        print(f"  {r['key']}: {tlist if tlist else 'NO MATCH'}")

    with open(OUT_MAP, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("Saved:", OUT_MAP)


if __name__ == "__main__":
    main()
