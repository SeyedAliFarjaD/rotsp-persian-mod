#!/usr/bin/env python3
"""Dump UI/OptionsMenu and GlobalMenusStringTable keys to translate cleanly."""
import json
with open(r"C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod\work\en_game_locres.json", encoding="utf-8") as f:
    doc = json.load(f)

for target in ("UI/OptionsMenu", "GlobalMenusStringTable", "DialogButtons", "UI/DialogButtons"):
    for ns in doc["namespaces"]:
        if ns["namespace"] == target:
            print(f"\n=== {target} ({len(ns['keys'])}) ===")
            for k in sorted(ns["keys"], key=lambda x: x["key"])[:120]:
                print(f"  {k['key']} = {k['value']!r}")
