#!/usr/bin/env python3
"""
Generates ALL 76 VO_EKO_M01_Intro_* (36) + VO_EKO_M01_IntroV2_* (40) Persian voice lines
using gemini-3.8-flash-tts / gemini-3.8-flash-lite-tts with automatic rotation across ALL
Gemini API tokens in C:/Click/tempenv.env (never prints or logs secrets).
Maps every line to exact verified Media/French/<XX>/<ID>.wem paths in Towers-Windows.pak
and merges everything into ch1_voice_manifest.json, ch1_wwise_wem_map.json, and ch1_wwise_sources.wsources.
"""
import base64
import glob
import json
import os
import struct
import subprocess
import time
import xml.etree.ElementTree as ET
import numpy as np
import requests
import soundfile as sf

BASE = r"C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod"
ENV_PATH = r"C:\Click\tempenv.env"
FR_JSON = os.path.join(BASE, "work", "fr_ca_ch1.json")
OUT_24K = os.path.join(BASE, "work", "voice_gemini_acted_24k")
OUT_48K = os.path.join(BASE, "work", "voice_gemini_acted_48k")
MANIFEST_PATH = os.path.join(BASE, "work", "ch1_voice_manifest.json")
MAP_PATH = os.path.join(BASE, "work", "ch1_wwise_wem_map.json")
XML_PATH = os.path.join(BASE, "work", "ch1_wwise_sources.wsources")
EV_FR = os.path.join(BASE, "work", "extracted", "Towers", "Content", "WWiseAudio", "Event", "French")
REPAK = os.path.join(BASE, "tools", "repak", "repak.exe")
PAK = r"C:\Program Files (x86)\Steam\steamapps\common\Revenge of the Savage Planet Demo\Windows\Towers\Content\Paks\Towers-Windows.pak"

os.makedirs(OUT_24K, exist_ok=True)
os.makedirs(OUT_48K, exist_ok=True)


def load_gemini_tokens(path: str):
    tokens = []
    with open(path, encoding="utf-8") as f:
        lines = [l.strip() for l in f]
    for i, line in enumerate(lines):
        if "gem" in line.lower() and "token" in line.lower() or line.lower().startswith("gemeni"):
            for j in range(i + 1, len(lines)):
                if lines[j] and not lines[j].startswith("#"):
                    if len(lines[j]) > 20 and lines[j] not in tokens:
                        tokens.append(lines[j])
                    break
    if not tokens:
        raise RuntimeError("No Gemini tokens found in " + path)
    tokens.reverse()  # newest token first
    return tokens


def auto_style(key: str, text: str) -> str:
    kl = key.lower()
    if "sample5" in kl:
        return "deep, playful, mock-serious robotic parody voice"
    if "sample" in kl:
        return "playful, varied, cheerful AI showing off voice options in natural Tehran Persian"
    if "afterhrvideo" in kl:
        return "mildly shocked, disappointed, vulnerable yet warm AI companion in natural Tehran Persian"
    if "newgamestart" in kl:
        return "warm, cheerful, energetic sci-fi adventure game AI companion introducing herself with excitement in natural Tehran Persian"
    if "combat" in kl or "gunblocker_reachblockerafter" in kl or "jumpgap_reached" in kl:
        return "urgent, pumped-up, playful action-adventure callout in lively natural Tehran Persian"
    if "reveal" in kl or "firsttimeinside" in kl or "passedblocker" in kl or "activation" in kl:
        return "relieved, delighted, adventurous wonder in warm natural Tehran Persian"
    if "hungrytree" in kl or "orangegoo" in kl or "cute" in kl or "approachfirstcreatures" in kl:
        return "playful, curious, amused and slightly cheeky sci-fi companion in vivid natural Tehran Persian"
    if "scanned" in kl or "resourcescollected_half" in kl or "confirmed" in kl:
        return "proud, upbeat, encouraging game companion in natural Tehran Persian"
    if "deadend" in kl or "pickle" in kl or "crossedjumpgap1" in kl:
        return "dry sarcastic humor, wry adventure companion in natural Tehran Persian"
    if "bypassedblocker" in kl:
        return "amused, surprised, cheeky teasing friend in natural Tehran Persian"
    return "upbeat, warm, witty sci-fi adventure game AI companion speaking vivid natural colloquial Tehran Persian"


def resample_2x(wav: np.ndarray) -> np.ndarray:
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
    tokens = load_gemini_tokens(ENV_PATH)
    print(f"Loaded {len(tokens)} Gemini API tokens (newest first).", flush=True)

    with open(FR_JSON, encoding="utf-8") as f:
        fr_doc = json.load(f)
    with open(MANIFEST_PATH, encoding="utf-8") as f:
        manifest = json.load(f)
    with open(MAP_PATH, encoding="utf-8") as f:
        wmap = json.load(f)
    existing = {m["key"] for m in manifest}

    todo = []
    for ns in fr_doc["namespaces"]:
        if ns["namespace"] == "DTB_VoiceOver_ScriptLines_Subtitles":
            for k in sorted(ns["keys"], key=lambda x: x["key"]):
                if (k["key"].startswith("VO_EKO_M01_Intro_") or k["key"].startswith("VO_EKO_M01_IntroV2_")) and k["key"] not in existing:
                    todo.append((k["key"], k["value"]))

    print(f"Found {len(todo)} Intro + IntroV2 lines to synthesize.", flush=True)

    # Index French BNKs & real pak WEM paths
    fr_by_stem = {os.path.splitext(os.path.basename(p))[0].lower(): (os.path.splitext(os.path.basename(p))[0], p)
                  for p in glob.glob(os.path.join(EV_FR, "**", "*.bnk"), recursive=True)}
    pak_list = subprocess.check_output([REPAK, "list", PAK], text=True)
    all_fr_wems = {int(l.rsplit("/", 1)[-1][:-4]): l for l in pak_list.splitlines()
                   if l.startswith("Towers/Content/WWiseAudio/Media/French/") and l.endswith(".wem")}

    url = "https://generativelanguage.googleapis.com/v1beta/interactions"
    models = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts"]
    t0 = time.time()
    added = 0
    new_wems = 0

    for idx, (key, fa_text) in enumerate(todo, 1):
        style = auto_style(key, fa_text)
        p24 = os.path.join(OUT_24K, f"{key}.wav")
        p48 = os.path.join(OUT_48K, f"{key}.wav")
        used = "cached"

        if not os.path.exists(p24) or os.path.getsize(p24) < 1000:
            ok = False
            last_err = None
            for rnd in range(5):
                for model in models:
                    for ti, api_key in enumerate(tokens):
                        try:
                            r = requests.post(
                                url,
                                headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
                                json={
                                    "model": model,
                                    "input": [{
                                        "type": "user_input",
                                        "content": [{
                                            "type": "text",
                                            "text": fa_text,
                                            "annotations": [{"type": "speech_metadata", "style": style}],
                                        }],
                                    }],
                                    "response_format": {"type": "audio"},
                                    "generation_config": {"speech_config": [{"voice": "Kore"}]},
                                },
                                timeout=(10, 45),
                            )
                            if r.status_code == 200:
                                data = r.json()
                                b64 = None
                                for step in data.get("steps", []):
                                    if step.get("type") == "model_output":
                                        for c in step.get("content", []):
                                            if c.get("type") == "audio" and c.get("data"):
                                                b64 = c["data"]
                                if b64:
                                    with open(p24, "wb") as f:
                                        f.write(base64.b64decode(b64))
                                    used = f"{model} (key#{ti+1})"
                                    ok = True
                                    break
                            last_err = f"{model}/key#{ti+1} HTTP {r.status_code}: {r.text[:100]}"
                        except Exception as e:
                            last_err = f"{model}/key#{ti+1} {type(e).__name__}"
                    if ok:
                        break
                if ok:
                    break
                print(f"    all slots busy for {key} (rnd {rnd+1}); sleeping 22s...", flush=True)
                time.sleep(22)
            if not ok:
                print(f"  [{idx:2d}/{len(todo)}] SKIPPED {key}: {last_err}", flush=True)
                break

        wav24, sr = sf.read(p24, dtype="float32")
        if wav24.ndim > 1:
            wav24 = wav24[:, 0]
        dur = len(wav24) / float(sr)
        peak = float(np.max(np.abs(wav24))) if len(wav24) else 0.0
        sf.write(p48, resample_2x(wav24) if sr == 24000 else wav24, 48000, subtype="PCM_16")

        manifest.append({
            "key": key, "speaker": "EKO", "voice": f"{used} / Kore (acted)",
            "style": style, "fa_text": fa_text,
            "duration_sec": round(dur, 3), "peak_raw": round(peak, 4),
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
            "key": key, "speaker": "EKO", "fa_text": fa_text,
            "wav_48k": p48, "duration_sec": round(dur, 3), "matched_targets": targets,
        })
        added += 1
        print(f"  [{idx:2d}/{len(todo)}] OK {key} [{used}] -> {dur:.2f}s ({len(targets)} WEM)", flush=True)

        # Save progress incrementally every 5 clips
        if added % 5 == 0:
            with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
                json.dump(manifest, f, ensure_ascii=False, indent=2)
            with open(MAP_PATH, "w", encoding="utf-8") as f:
                json.dump(wmap, f, ensure_ascii=False, indent=2)

    # Final save
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    with open(MAP_PATH, "w", encoding="utf-8") as f:
        json.dump(wmap, f, ensure_ascii=False, indent=2)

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

    print(f"\nDONE! Added {added}/{len(todo)} Intro+IntroV2 voices ({new_wems} new WEMs) in {time.time()-t0:.1f}s!")
    print(f"Total voiced lines: {len(manifest)} | Total unique WEM targets: {len(seen)}")


if __name__ == "__main__":
    main()
