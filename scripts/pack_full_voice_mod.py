#!/usr/bin/env python3
"""
Converts ALL 66 acted Gemini 3.8 TTS Persian 48 kHz WAVs into Wwise Custom Vorbis (.wem)
using standalone wav2wem.exe (-q 5, 48000 Hz mono, exact Audiokinetic RIFF fmt 0x42 header),
stages all 131 exact Media/French/<XX>/<ID>.wem files into mod_ch1_root,
and packs ONE complete extract-and-play mod pak (text + Vazirmatn RTL + voices)!
"""
import json
import os
import shutil
import subprocess
import sys

BASE = r"C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod"
WAV2WEM = os.path.join(BASE, "tools", "wav2wem", "wav2wem.exe")
VGMSTREAM = os.path.join(BASE, "tools", "vgmstream", "vgmstream-cli.exe")
REPAK = os.path.join(BASE, "tools", "repak", "repak.exe")
MAP_PATH = os.path.join(BASE, "work", "ch1_wwise_wem_map.json")
WEM_CACHE = os.path.join(BASE, "work", "wem_gemini_q5")
MOD_ROOT = os.path.join(BASE, "work", "mod_ch1_root")
OUT_PAK = r"C:\Program Files (x86)\Steam\steamapps\common\Revenge of the Savage Planet Demo\Windows\Towers\Content\Paks\~mods\ROTSP_Persian_Ch1_P.pak"

os.makedirs(WEM_CACHE, exist_ok=True)

with open(MAP_PATH, encoding="utf-8") as f:
    wmap = json.load(f)

converted = 0
staged = 0
total_bytes = 0
errors = []

for entry in wmap:
    wav_path = entry["wav_48k"]
    key = entry["key"]
    if not os.path.exists(wav_path):
        errors.append(f"Missing WAV: {wav_path}")
        continue
    cached_wem = os.path.join(WEM_CACHE, f"{key}.wem")
    if not os.path.exists(cached_wem) or os.path.getsize(cached_wem) < 100:
        subprocess.check_call([WAV2WEM, wav_path, "-o", cached_wem, "-q", "5"], stdout=subprocess.DEVNULL)
        converted += 1

    # Stage into every mapped Media/French/<XX>/<ID>.wem path
    for t in entry["matched_targets"]:
        dst = os.path.join(MOD_ROOT, t["target_wem_path"].replace("/", os.sep))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(cached_wem, dst)
        staged += 1
        total_bytes += os.path.getsize(dst)

print(f"Converted {converted} new WEMs | Staged {staged} Media/French/*.wem files ({total_bytes / (1024*1024):.2f} MB total voice WEMs).")
if errors:
    print("ERRORS:", errors)
    sys.exit(1)

# Verify one random staged WEM with vgmstream-cli
sample_wem = os.path.join(MOD_ROOT, wmap[0]["matched_targets"][0]["target_wem_path"].replace("/", os.sep))
print("\n=== vgmstream verification on staged game WEM ===")
subprocess.check_call([VGMSTREAM, "-m", sample_wem])

# Repack ONE complete mod pak: 7,391 Persian strings + Vazirmatn v33.003 + 131 Persian WEMs!
print("\n=== Packing complete ROTSP_Persian_Ch1_P.pak (text + fonts + voice) ===")
subprocess.check_call([REPAK, "pack", "--version", "V11", "--mount-point", "../../../", "--path-hash-seed", "3605875493", MOD_ROOT, OUT_PAK])
subprocess.check_call([REPAK, "info", OUT_PAK])
print(f"Final PAK size: {os.path.getsize(OUT_PAK) / (1024*1024):.2f} MB ({os.path.getsize(OUT_PAK)} bytes)")
