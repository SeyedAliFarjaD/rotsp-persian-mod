#!/usr/bin/env python3
"""Dump Chapter 1 (Q100 / M01) strings and build glossary + speaker audit."""
import json, re
from collections import Counter

LOC_PATH = r"C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod\work\en_game_locres.json"
with open(LOC_PATH, encoding="utf-8") as f:
    doc = json.load(f)

ch1_namespaces = {
    "Quest/QUEST_100_Substates",
    "Quest/Q100_FindYourHabitat",
    "Quest/Q100_StringTable",
    "OfficialDemoStringTable",
}

ch1_strings = {}
for ns in doc["namespaces"]:
    name = ns["namespace"]
    if name in ch1_namespaces:
        ch1_strings[name] = {k["key"]: k["value"] for k in ns["keys"]}
    elif name == "DTB_VoiceOver_ScriptLines_Subtitles":
        m01 = {}
        speakers = Counter()
        for k in ns["keys"]:
            key = k["key"]
            parts = key.split("_")
            if parts[0] == "VO" and len(parts) >= 2:
                speakers[parts[1]] += 1
            if parts[0] == "VO" and len(parts) >= 3 and parts[2] in ("M01", "M00", "Intro", "Onboarding", "Tutorial", "Tuto"):
                m01[key] = k["value"]
            elif key.startswith("SUB_ADVERT_Alta_00") or key.startswith("SUB_ADVERT_Alta_01"):
                m01[key] = k["value"]
        ch1_strings["DTB_VoiceOver_ScriptLines_Subtitles_CH1"] = m01
        print("All VO speakers:", speakers.most_common())

out_path = r"C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod\work\ch1_source.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(ch1_strings, f, ensure_ascii=False, indent=2)

total = 0
for ns, d in ch1_strings.items():
    print(f"  {ns}: {len(d)} keys")
    total += len(d)
print(f"Total Chapter 1 scoped keys: {total}")

# Print sample of M01 VO lines to check tone & recurring glossary terms
print("\n=== Sample M01 VO Lines ===")
m01 = ch1_strings["DTB_VoiceOver_ScriptLines_Subtitles_CH1"]
for k in sorted(m01.keys())[:25]:
    print(f"  [{k}] = {m01[k]!r}")

# Extract frequent capitalized terms across the WHOLE game for glossary grounding
cap_counter = Counter()
for ns in doc["namespaces"]:
    for k in ns["keys"]:
        for m in re.findall(r"\b[A-Z][a-zA-Z0-9'-]{2,}\b", k["value"]):
            if m not in ("The", "You", "Your", "This", "That", "And", "For", "With", "From", "Press", "Hold", "When", "What", "Have", "Will", "Can", "Not", "But", "Are", "All", "Use", "Get", "Try", "Just", "Don", "Now", "Here", "There", "Out", "Into", "Some", "More", "They", "Then", "Like", "Only", "Make", "Find", "Look", "Keep", "Take", "Back", "Time", "New", "One", "Two", "Well", "Let", "Yes", "How", "Why", "Who", "Where", "Good", "Great", "Nice", "Really", "Very", "Much", "Too", "Even", "Also", "Still", "Over", "Down", "Wait", "Stop", "Come", "Need", "Want", "Know", "See", "Way", "Day", "Got", "Did", "Does", "Was", "Were", "Been", "Being", "Its", "She", "Him", "Her", "Our", "His", "Their", "These", "Those", "Them", "Because", "About", "After", "Before", "While", "Through", "Right", "Left", "First", "Last", "Next", "Best", "Most", "Other", "Every", "Always", "Never"):
                cap_counter[m] += 1
print("\n=== Top 50 Whole-Game Proper Nouns / Terms ===")
for term, cnt in cap_counter.most_common(50):
    print(f"  {term}: {cnt}")
