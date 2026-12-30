#!/usr/bin/env python3
"""
Translates ALL remaining untranslated gameplay, UI, quest, Kindex, build-mode, upgrade,
creature, loot, achievement, map, and options strings in Game.locres using our whole-game glossary.
Skips CreditsDataTable_New, PLACEHOLDER, DoNotTranslate, and pure numbers/symbols.
Runs 3 parallel workers (one per Gemini token from C:/Click/tempenv.env; never prints secrets).
Saves incrementally to work/rest_of_game_cache.json (100% resumable).
"""
import json
import os
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

BASE = r"C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod"
ENV_PATH = r"C:\Click\tempenv.env"
EN_JSON = os.path.join(BASE, "work", "en_game_locres.json")
FR_JSON = os.path.join(BASE, "work", "fr_ca_ch1.json")
GLOSS_PATH = os.path.join(BASE, "work", "glossary_and_speakers.json")
CACHE_PATH = os.path.join(BASE, "work", "rest_of_game_cache.json")

FA_RE = re.compile(r"[\u0600-\u06FF]")
ALPHA_RE = re.compile(r"[A-Za-z]{2,}")
TAG_RE = re.compile(r"\{[a-zA-Z0-9_]+\}|<action\s+id=\"[^\"]+\"/>")
SKIP_NS = {"CreditsDataTable_New", "DTB_VoiceOver_ScriptLines_Subtitles"}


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
    tokens.reverse()
    return tokens


def build_system_prompt(gloss: dict) -> str:
    return (
        "You are an expert Persian (Farsi) video game localizer translating ALL remaining UI, quest, "
        "Kindex, upgrade, build-mode, creature, item, and achievement text for 'Revenge of the Savage Planet'.\n"
        "Rules:\n"
        "1. Use crisp, natural, witty gaming Persian (concise for UI labels/buttons, witty/readable for descriptions).\n"
        "2. Always use proper Persian ZWNJ (نیم‌فاصله U+200C) in verbs/plurals/compounds (می‌کند، توانایی‌ها).\n"
        "3. PRESERVE ALL placeholders ({0}, {displayname}, {resources}, etc.), inline tags (<action id=\"...\"/>), "
        "and line breaks (\\r\\n or \\n) EXACTLY.\n"
        "4. Use this exact whole-game glossary consistently:\n"
        + json.dumps(gloss["glossary"], ensure_ascii=False)
        + "\n5. Return ONLY a valid JSON object mapping each input ID key to its Persian translation string. "
        "Do NOT omit any key. Do NOT include markdown fences or commentary."
    )


def call_gemini_json(tokens, sys_prompt, batch_items, worker_idx):
    url = "https://generativelanguage.googleapis.com/v1/interactions"
    models = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-helium"]
    payload_input = {uid: val for uid, _, _, val in batch_items}
    user_msg = "Translate these game strings into Persian JSON:\n" + json.dumps(payload_input, ensure_ascii=False)

    last_err = None
    for rnd in range(3):
        for model in models:
            for ti in range(len(tokens)):
                idx = (worker_idx + ti) % len(tokens)
                api_key = tokens[idx]
                try:
                    r = requests.post(
                        url,
                        headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
                        json={
                            "model": model,
                            "system_instruction": sys_prompt,
                            "input": user_msg,
                            "response_format": {"type": "text"},
                            "generation_config": {"temperature": 0.25},
                        },
                        timeout=(10, 60),
                    )
                    if r.status_code == 200:
                        data = r.json()
                        txt_parts = []
                        for step in data.get("steps", []):
                            if step.get("type") == "model_output":
                                for c in step.get("content", []):
                                    if c.get("type") == "text" and c.get("text"):
                                        txt_parts.append(c["text"])
                        raw = "".join(txt_parts).strip()
                        if raw.startswith("```"):
                            raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.S).strip()
                        parsed = json.loads(raw)
                        if isinstance(parsed, dict) and len(parsed) >= len(batch_items) * 0.7:
                            return parsed, f"{model}/k{idx+1}", False
                        last_err = f"{model}/k{idx+1} incomplete ({len(parsed)}/{len(batch_items)})"
                    else:
                        last_err = f"{model}/k{idx+1} HTTP {r.status_code}: {r.text[:100]}"
                except Exception as e:
                    last_err = f"{model}/k{idx+1} {type(e).__name__}"
        time.sleep(6)
    return None, last_err, True


def main():
    tokens = load_gemini_tokens(ENV_PATH)
    print(f"Loaded {len(tokens)} Gemini API tokens.", flush=True)

    with open(GLOSS_PATH, encoding="utf-8") as f:
        gloss = json.load(f)
    with open(EN_JSON, encoding="utf-8") as f:
        en_doc = json.load(f)
    with open(FR_JSON, encoding="utf-8") as f:
        fa_doc = json.load(f)

    cache = {}
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH, encoding="utf-8") as f:
            cache = json.load(f)

    fa_map = {}
    for ns in fa_doc["namespaces"]:
        for k in ns["keys"]:
            fa_map[f"{ns['namespace']}||{k['key']}"] = k["value"]

    todo = []
    for ns in en_doc["namespaces"]:
        n = ns["namespace"]
        if n in SKIP_NS:
            continue
        for k in ns["keys"]:
            val = k["value"]
            uid = f"{n}||{k['key']}"
            if uid in cache or FA_RE.search(fa_map.get(uid, "")):
                continue
            if not ALPHA_RE.search(val):
                continue
            if "PLACEHOLDER" in val or "DoNotTranslate" in val or "DONOTTRANSLATE" in val:
                continue
            todo.append((uid, n, k["key"], val))

    # Deduplicate by unique English source string so we translate far fewer tokens!
    by_src = {}
    for uid, n, key, val in todo:
        by_src.setdefault(val, []).append(uid)
    unique_items = [(f"u{i}", "", "", src) for i, src in enumerate(by_src.keys())]
    uid_map = {f"u{i}": (src, by_src[src]) for i, src in enumerate(by_src.keys())}

    print(f"Cached: {len(cache)} | Remaining entries: {len(todo)} | Unique strings to translate: {len(unique_items)}", flush=True)
    sys_prompt = build_system_prompt(gloss)

    # Sort short first so UI/menus/quests finish earliest even if quota runs out
    unique_items.sort(key=lambda x: len(x[3]))
    batches = []
    cur = []
    cur_chars = 0
    for item in unique_items:
        cur.append(item)
        cur_chars += len(item[3])
        if len(cur) >= 45 or cur_chars >= 3500:
            batches.append(cur)
            cur = []
            cur_chars = 0
    if cur:
        batches.append(cur)

    print(f"Prepared {len(batches)} compact batches.", flush=True)

    lock = threading.Lock()
    stop_flag = threading.Event()
    t0 = time.time()
    done_cnt = 0

    def run_batch(bi, batch):
        if stop_flag.is_set():
            return bi, "stopped", 0, len(batch), len(cache), True
        parsed, used, failed = call_gemini_json(tokens, sys_prompt, batch, bi % len(tokens))
        if failed or parsed is None:
            stop_flag.set()
            return bi, used, 0, len(batch), len(cache), True
        kept = 0
        with lock:
            for uid, _, _, src in batch:
                val = parsed.get(uid)
                if isinstance(val, str) and val.strip():
                    if sorted(TAG_RE.findall(src)) == sorted(TAG_RE.findall(val)):
                        _, orig_uids = uid_map[uid]
                        for ouid in orig_uids:
                            cache[ouid] = val
                        kept += 1
            with open(CACHE_PATH, "w", encoding="utf-8") as f:
                json.dump(cache, f, ensure_ascii=False, indent=2)
            total_now = len(cache)
        return bi, used, kept, len(batch), total_now, False

    with ThreadPoolExecutor(max_workers=len(tokens)) as ex:
        futs = [ex.submit(run_batch, bi, b) for bi, b in enumerate(batches, 1)]
        for fut in as_completed(futs):
            bi, used, kept, bsz, total_now, stopped = fut.result()
            done_cnt += 1
            if stopped and used != "stopped":
                print(f"  [{done_cnt:3d}/{len(batches)}] QUOTA/STOP at Batch {bi}: {used}", flush=True)
            elif used != "stopped":
                print(f"  [{done_cnt:3d}/{len(batches)}] Batch {bi:3d} [{used}] -> kept {kept}/{bsz} (entries cached: {total_now})", flush=True)

    # Apply everything cached so far into fr_ca_ch1.json
    applied = 0
    for ns in fa_doc["namespaces"]:
        n = ns["namespace"]
        for k in ns["keys"]:
            uid = f"{n}||{k['key']}"
            if not FA_RE.search(k["value"]) and uid in cache:
                k["value"] = cache[uid].replace("\x9a", "")
                applied += 1

    with open(FR_JSON, "w", encoding="utf-8") as f:
        json.dump(fa_doc, f, ensure_ascii=False, indent=2)

    print(f"\nDONE in {time.time()-t0:.1f}s! Applied {applied} new non-subtitle Persian strings (total cached: {len(cache)}).")
    subprocess.check_call([sys.executable, os.path.join(BASE, "scripts", "apply_vazir_and_rtl.py")])


if __name__ == "__main__":
    main()
