#!/usr/bin/env python3
"""
1. Verifies Vazirmatn-UI-SemiBold / Regular OpenType shaping tables (GSUB/GPOS)
   and 100% glyph coverage for every single character in our translated Persian text.
2. Applies safe Right-to-Left Mark (U+200F) to Persian lines starting with neutral/LTR
   chars or inline tags (<action id="..."/>, {check}, etc.) so UE 5.3 ICU BiDi keeps
   punctuation & tags properly ordered inside the fr-CA locale.
3. Stages Vazirmatn into the game's 3 Arabic/Persian fallback font paths inside mod_ch1_root.
4. Rebuilds Game.locres and verifies integrity.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
from fontTools.ttLib import TTFont

BASE = r"C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod"
VDIR = os.path.join(BASE, "tools", "vazirmatn", "unpacked")
IN_JSON = os.path.join(BASE, "work", "fr_ca_ch1.json")
OUT_JSON = os.path.join(BASE, "work", "fr_ca_ch1_rtl.json")
MOD_ROOT = os.path.join(BASE, "work", "mod_ch1_root")
OUT_LOCRES = os.path.join(MOD_ROOT, "Towers", "Content", "Localization", "Game", "fr-CA", "Game.locres")
REPAK = os.path.join(BASE, "tools", "repak", "repak.exe")
OUT_PAK = r"C:\Program Files (x86)\Steam\steamapps\common\Revenge of the Savage Planet Demo\Windows\Towers\Content\Paks\~mods\ROTSP_Persian_Ch1_P.pak"

RLM = "\u200f"
FA_RE = re.compile(r"[\u0600-\u06FF]")
TS_RE = re.compile(r"^<\d{2}:\d{2}\.\d{2}>")


def main():
    sb = glob.glob(os.path.join(VDIR, "**", "Vazirmatn-UI-SemiBold.ttf"), recursive=True)[0]
    rg = glob.glob(os.path.join(VDIR, "**", "Vazirmatn-UI-Regular.ttf"), recursive=True)[0]

    for label, path in [("Vazirmatn-UI-SemiBold", sb), ("Vazirmatn-UI-Regular", rg)]:
        tt = TTFont(path)
        cmap = tt.getBestCmap()
        req = "آابپتثجچحخدذرزژسشصضطظعغفقکگلمنوهی۰۱۲۳۴۵۶۷۸۹،؛؟«»\u200c\u200f"
        missing = [f"{repr(c)} U+{ord(c):04X}" for c in req if ord(c) not in cmap]
        print(f"{label}: GSUB={'GSUB' in tt}, GPOS={'GPOS' in tt}, missing_core={missing}")
        if missing:
            raise RuntimeError(f"{label} missing core Persian glyphs: {missing}")

    with open(IN_JSON, encoding="utf-8") as f:
        doc = json.load(f)

    # Check every unique char across translated Persian strings
    chars = set()
    rlm_added = 0
    for ns in doc["namespaces"]:
        for k in ns["keys"]:
            val = k["value"]
            if not FA_RE.search(val):
                continue
            chars.update(val)
            # Apply RLM per line where a Persian line begins with a neutral/LTR char or tag
            sep = "\r\n" if "\r\n" in val else "\n"
            lines = val.split(sep)
            new_lines = []
            changed = False
            for line in lines:
                stripped = line.lstrip()
                if stripped and FA_RE.search(stripped) and not stripped.startswith(RLM):
                    # Preserve timestamp prefix for timed subtitles (<00:00.00>)
                    m_ts = TS_RE.match(stripped)
                    if m_ts:
                        after_ts = stripped[m_ts.end():]
                        if after_ts and not ("\u0600" <= after_ts[0] <= "\u06FF") and not after_ts.startswith(RLM):
                            new_lines.append(m_ts.group(0) + RLM + after_ts)
                            rlm_added += 1
                            changed = True
                            continue
                    elif not ("\u0600" <= stripped[0] <= "\u06FF"):
                        lead_ws = line[:len(line) - len(stripped)]
                        new_lines.append(lead_ws + RLM + stripped)
                        rlm_added += 1
                        changed = True
                        continue
                new_lines.append(line)
            if changed:
                k["value"] = sep.join(new_lines)

    chars -= {"\r", "\n", "\t"}
    cmap_sb = TTFont(sb).getBestCmap()
    missing_game = [f"{repr(c)} U+{ord(c):04X}" for c in sorted(chars) if ord(c) not in cmap_sb]
    print(f"Checked {len(chars)} unique characters across all Persian strings.")
    print(f"Missing in Vazirmatn-UI-SemiBold: {missing_game}")
    print(f"Added BiDi RLM (U+200F) to {rlm_added} Persian lines starting with neutral/LTR chars or tags.")

    # Save RTL-polished JSON and rebuild Game.locres
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
    subprocess.check_call([sys.executable, os.path.join(BASE, "scripts", "locres_tool.py"), "build", OUT_JSON, OUT_LOCRES])
    subprocess.check_call([sys.executable, os.path.join(BASE, "scripts", "locres_tool.py"), "stats", OUT_LOCRES])

    # Stage Vazirmatn into the game's 3 Arabic/Persian fallback font paths
    font_targets = [
        (sb, os.path.join(MOD_ROOT, "Towers", "Content", "UI", "Fonts", "NotoKufiArabic-SemiBold.ufont")),
        (sb, os.path.join(MOD_ROOT, "Towers", "Content", "UI", "Fonts", "NotoNastaliqUrdu-SemiBold.ufont")),
        (rg, os.path.join(MOD_ROOT, "Engine", "Content", "Slate", "Fonts", "NotoNaskhArabicUI-Regular.ttf")),
    ]
    for src, dst in font_targets:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        print(f"Bundled {os.path.basename(src)} -> {os.path.relpath(dst, MOD_ROOT)} ({os.path.getsize(dst)} bytes)")

    # Repack ROTSP_Persian_Ch1_P.pak (text + RTL marks + Vazirmatn fonts)
    subprocess.check_call([REPAK, "pack", "--version", "V11", "--mount-point", "../../../", "--path-hash-seed", "3605875493", MOD_ROOT, OUT_PAK])
    print("\n=== Final Pak Verification ===")
    subprocess.check_call([REPAK, "info", OUT_PAK])
    subprocess.check_call([REPAK, "list", OUT_PAK])
    print(f"Final pak size: {os.path.getsize(OUT_PAK)} bytes")


if __name__ == "__main__":
    main()
