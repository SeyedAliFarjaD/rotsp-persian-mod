#!/usr/bin/env python3
"""Audit quests, speakers, and proper-noun terms for glossary + Chapter 1 scoping."""
import json
import re
from collections import Counter

LOC_PATH = r"C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod\work\en_game_locres.json"
with open(LOC_PATH, encoding="utf-8") as f:
    doc = json.load(f)

print("=== QUEST / DEMO / TUTORIAL NAMESPACES ===")
for ns in sorted(doc["namespaces"], key=lambda x: x["namespace"]):
    n = ns["namespace"]
    if any(w in n.lower() for w in ("quest", "demo", "tut", "intro", "onboarding")):
        print(f"  {n}: {len(ns['keys'])} keys")

print("\n=== VO SPEAKER & MISSION PREFIXES ===")
speakers = Counter()
missions = Counter()
m01_keys = []
for ns in doc["namespaces"]:
    if ns["namespace"] == "DTB_VoiceOver_ScriptLines_Subtitles":
        for k in ns["keys"]:
            key = k["key"]
            parts = key.split("_")
            if parts[0] == "VO" and len(parts) >= 3:
                speakers[parts[1]] += 1
                missions[f"{parts[1]}_{parts[2]}"] += 1
                if parts[2] in ("M01", "M00", "Intro", "Onboarding", "Tutorial", "Tuto"):
                    m01_keys.append(key)
            elif parts[0] == "SUB" and len(parts) >= 2:
                speakers[f"SUB_{parts[1]}"] += 1
            else:
                speakers[parts[0]] += 1

print("Speakers:", speakers.most_common(30))
print("Top Speaker_Section:", missions.most_common(40))
print(f"\nFound {len(m01_keys)} M00/M01/Intro/Tutorial VO keys:")
for mk in sorted(m01_keys)[:25]:
    print(" ", mk)

print("\n=== QUEST_100_Substates (first 15) ===")
for ns in doc["namespaces"]:
    if ns["namespace"] == "Quest/QUEST_100_Substates":
        for k in ns["keys"][:15]:
            print(f"  [{k['key']}] = {k['value']!r}")

print("\n=== QuestInfosDataTable (first 20) ===")
for ns in doc["namespaces"]:
    if ns["namespace"] == "QuestInfosDataTable":
        for k in ns["keys"][:20]:
            print(f"  [{k['key']}] = {k['value']!r}")
