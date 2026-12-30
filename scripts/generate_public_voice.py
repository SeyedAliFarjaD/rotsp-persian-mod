#!/usr/bin/env python3
"""
Generate core Public/Global Persian voice lines using tiny-ava v2 (Mana voice, id=2),
map them to exact verified Media/French/<XX>/<ID>.wem paths in Towers-Windows.pak,
and merge them into work/ch1_wwise_sources.wsources.
"""
import json
import os
import subprocess
import time
import xml.etree.ElementTree as ET
import glob
import struct
import numpy as np
import onnxruntime as ort
import soundfile as sf

BASE = r"C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod"
CFG_PATH = os.path.join(BASE, "models", "tiny-ava", "onnx", "tiny-ava-v2.json")
ONNX_PATH = os.path.join(BASE, "models", "tiny-ava", "onnx", "tiny-ava-v2.onnx")
OUT_24K = os.path.join(BASE, "work", "voice_ch1_24k")
OUT_48K = os.path.join(BASE, "work", "voice_ch1_48k")
EV_FR = os.path.join(BASE, "work", "extracted", "Towers", "Content", "WWiseAudio", "Event", "French")
REPAK = os.path.join(BASE, "tools", "repak", "repak.exe")
PAK = r"C:\Program Files (x86)\Steam\steamapps\common\Revenge of the Savage Planet Demo\Windows\Towers\Content\Paks\Towers-Windows.pak"
MANIFEST_PATH = os.path.join(BASE, "work", "ch1_voice_manifest.json")
MAP_PATH = os.path.join(BASE, "work", "ch1_wwise_wem_map.json")
XML_PATH = os.path.join(BASE, "work", "ch1_wwise_sources.wsources")

with open(CFG_PATH, encoding="utf-8") as f:
    cfg = json.load(f)
SYM2ID = {s: i for i, s in enumerate(cfg["symbols"])}
VOICE_MANA = 2

PUBLIC_LINES = [
    ("VO_EKO_PlayerRespawnAfterDeath_02", "EKO",
     "خب، حتماً حس خیلی ناخوشایندی داشته.",
     "x o b , <sp> h a t m a n <sp> h e s s e <sp> x e j l i <sp> n ɑ x o ʃ ɑ j a n d i <sp> d ɑ ʃ t e .",
     1.0, 1.06),
    ("VO_EKO_PlayerRespawnAfterDeath_03", "EKO",
     "و... برگشتیم!",
     "v a … <sp> b a r ɡ a ʃ t i m !",
     1.02, 1.1),
    ("VO_EKO_CaptureCreature_Generic_01", "EKO",
     "و... مستقیم رفت سمت پایگاه! دیگه صبرم تموم شده مثل یه پینیاتای تپل بازش کنم!",
     "v a … <sp> m o s t a q i m <sp> r a f t <sp> s a m t e <sp> p ɑ j ɡ ɑ h ! <sp> d i ɡ e <sp> s a b r a m <sp> t a m u m <sp> ʃ o d e <sp> m e s l e <sp> j e <sp> p i n j ɑ t ɑ j e <sp> t o p o l <sp> b ɑ z e ʃ <sp> k o n a m !",
     1.04, 1.08),
    ("VO_EKO_CaptureCreature_Generic_02", "EKO",
     "آفرین! عجب نمونه‌ی خوبی.",
     "ɑ f a r i n ! <sp> a dʒ a b <sp> n e m u n e j e <sp> x u b i .",
     1.0, 1.08),
    ("VO_EKO_CaptureCreature_Generic_03", "EKO",
     "امروز نه، هیولا!",
     "e m r u z <sp> n a , <sp> h e j u l ɑ !",
     1.06, 1.1),
    ("VO_EKO_CaptureCreature_Generic_04", "EKO",
     "بوم! مستقیم رفت خونه.",
     "b u m ! <sp> m o s t a q i m <sp> r a f t <sp> x u n e .",
     1.06, 1.1),
    ("VO_EKO_CaptureCreature_Generic_05", "EKO",
     "گرفتمش!",
     "ɡ e r e f t a m e ʃ !",
     1.08, 1.1),
    ("VO_EKO_TryExitHabitat_NeedToWatchVideo_Generic_03", "EKO",
     "یه ویدیو هست که اول باید ببینیش!",
     "j e <sp> v i d i j o <sp> h a s t <sp> k e <sp> a v v a l <sp> b ɑ j a d <sp> b e b i n i ʃ !",
     1.02, 1.08),
    ("VO_EKO_TryExitHabitat_NeedToWatchVideo_Generic_02", "EKO",
     "نه! نمی‌تونم بذارم بری. باید اون ویدیو را ببینیم... یا حداقل شروعش کنی و ردش کنی.",
     "n a ! <sp> n e m i t u n a m <sp> b e z ɑ r a m <sp> b e r i . <sp> b ɑ j a d <sp> u n <sp> v i d i j o <sp> r ɑ <sp> b e b i n i m … <sp> j ɑ <sp> h a d d e a q a l <sp> ʃ o r u ʔ e ʃ <sp> k o n i <sp> o <sp> r a d d e ʃ <sp> k o n i .",
     1.02, 1.08),
    ("VO_EKO_BaseEvent_VerminInfestation_ClearedAllVermin_01", "EKO",
     "خب، فکر کنم آخرینش هم رفت. همه‌چیز دوباره برق می‌زنه... یا حداقل به کثیفی قبل نیست.",
     "x o b , <sp> f e k r <sp> k o n a m <sp> ɑ x a r i n e ʃ <sp> h a m <sp> r a f t . <sp> h a m e tʃ i z <sp> d o b ɑ r e <sp> b a r q <sp> m i z a n e … <sp> j ɑ <sp> h a d d e a q a l <sp> b e <sp> k a s i f i j e <sp> q a b l <sp> n i s t .",
     1.0, 1.08),
]


def resample_2x(wav):
    n = len(wav)
    return np.interp(np.linspace(0, n - 1, n * 2), np.arange(n), wav).astype(np.float32)


def parse_bnk_sounds(path):
    with open(path, "rb") as f:
        data = f.read()
    pos, sounds = 0, []
    while pos + 8 <= len(data):
        tag = data[pos:pos + 4]
        size, = struct.unpack_from("<I", data, pos + 4)
        body = data[pos + 8:pos + 8 + size]
        if tag == b"HIRC" and size >= 4:
            cnt, = struct.unpack_from("<I", body, 0)
            hp = 4
            for _ in range(cnt):
                if hp + 5 > len(body):
                    break
                ot = body[hp]
                ol, = struct.unpack_from("<I", body, hp + 1)
                ob = body[hp + 5:hp + 5 + ol]
                if ot == 2 and len(ob) >= 17:
                    sid, pid, st, src_id, ms = struct.unpack_from("<IIBII", ob, 0)
                    sounds.append({"source_id": src_id, "stream_type": st, "plugin_id": pid})
                hp += 5 + ol
        pos += 8 + size
    return sounds


def main():
    sess = ort.InferenceSession(ONNX_PATH, providers=["CPUExecutionProvider"])
    with open(MANIFEST_PATH, encoding="utf-8") as f:
        manifest = json.load(f)
    with open(MAP_PATH, encoding="utf-8") as f:
        wmap = json.load(f)
    existing_keys = {m["key"] for m in manifest}

    # Index French BNKs & real pak WEM paths
    fr_by_stem = {os.path.splitext(os.path.basename(p))[0].lower(): (os.path.splitext(os.path.basename(p))[0], p)
                  for p in glob.glob(os.path.join(EV_FR, "**", "*.bnk"), recursive=True)}
    pak_list = subprocess.check_output([REPAK, "list", PAK], text=True)
    all_fr_wems = {int(l.rsplit("/", 1)[-1][:-4]): l for l in pak_list.splitlines()
                   if l.startswith("Towers/Content/WWiseAudio/Media/French/") and l.endswith(".wem")}

    t0 = time.time()
    new_wems = 0
    for key, speaker, fa_text, ipa_str, speed, pr in PUBLIC_LINES:
        if key in existing_keys:
            continue
        ids = [SYM2ID["<bos>"]] + [SYM2ID[s] for s in ipa_str.split()] + [SYM2ID["<eos>"]]
        audio, _ = sess.run(None, {
            "tokens": np.array([ids], dtype=np.int64),
            "stress": np.array([[0] * len(ids)], dtype=np.int64),
            "voice": np.array([VOICE_MANA], dtype=np.int64),
            "speed": np.array([speed], dtype=np.float32),
            "pitch_shift": np.array([0.0], dtype=np.float32),
            "pitch_range": np.array([pr], dtype=np.float32),
        })
        wav24 = audio[0].astype(np.float32)
        peak = float(np.max(np.abs(wav24)))
        if peak > 1e-6:
            wav24 = wav24 / peak * 0.92
        dur = len(wav24) / 24000.0
        p24 = os.path.join(OUT_24K, f"{key}.wav")
        p48 = os.path.join(OUT_48K, f"{key}.wav")
        sf.write(p24, wav24, 24000, subtype="PCM_16")
        sf.write(p48, resample_2x(wav24), 48000, subtype="PCM_16")

        manifest.append({
            "key": key, "speaker": speaker, "voice": "tiny-ava-v2 / mana (id=2)",
            "fa_text": fa_text, "duration_sec": round(dur, 3), "peak_raw": round(peak, 4),
            "wav_24k": p24, "wav_48k": p48,
        })

        targets = []
        for c in (f"Play_{key}_Female", f"Play_{key}_Male", f"Play_{key}"):
            if c.lower() in fr_by_stem:
                stem, bp = fr_by_stem[c.lower()]
                for s in parse_bnk_sounds(bp):
                    wid = s["source_id"]
                    if wid in all_fr_wems:
                        targets.append({
                            "event_name": stem,
                            "bnk_file": os.path.relpath(bp, os.path.join(BASE, "work", "extracted")),
                            "source_id": wid,
                            "stream_type": s["stream_type"],
                            "plugin_id": s["plugin_id"],
                            "target_wem_path": all_fr_wems[wid],
                        })
                        new_wems += 1
        wmap.append({
            "key": key, "speaker": speaker, "fa_text": fa_text,
            "wav_48k": p48, "duration_sec": round(dur, 3), "matched_targets": targets,
        })
        print(f"  OK {key} -> {dur:.2f}s ({len(targets)} WEM targets)")

    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    with open(MAP_PATH, "w", encoding="utf-8") as f:
        json.dump(wmap, f, ensure_ascii=False, indent=2)

    # Rebuild merged wsources XML
    root = ET.Element("ExternalSourcesList", SchemaVersion="1", Root=OUT_48K)
    seen = set()
    for entry in wmap:
        wav_name = os.path.basename(entry["wav_48k"])
        for t in entry["matched_targets"]:
            wid = t["source_id"]
            if wid in seen:
                continue
            seen.add(wid)
            ET.SubElement(root, "Source", Path=wav_name, Conversion="Vorbis Quality High", Destination=str(wid))
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(XML_PATH, encoding="utf-8", xml_declaration=True)

    print(f"\nDone in {time.time() - t0:.2f}s! Added {new_wems} new WEM targets.")
    print(f"Total voiced lines: {len(manifest)} | Total unique WEM targets in wsources: {len(seen)}")


if __name__ == "__main__":
    main()
