#!/usr/bin/env python3
"""
Translates ALL remaining DTB_VoiceOver_ScriptLines_Subtitles strings (1,289 lines)
into natural, witty, speaker-aware Persian using our whole-game glossary & speaker guide.
Uses Gemini Helium (gemini-helium) rotating across all 3 tokens in C:/Click/tempenv.env
(never prints or logs secrets). Saves incrementally after every batch to work/subtitles_full_cache.json.
"""
import json
import os
import re
import subprocess
import sys
import time
import requests

BASE = r"C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod"
ENV_PATH = r"C:\Click\tempenv.env"
EN_JSON = os.path.join(BASE, "work", "en_game_locres.json")
FR_JSON = os.path.join(BASE, "work", "fr_ca_ch1.json")
GLOSS_PATH = os.path.join(BASE, "work", "glossary_and_speakers.json")
CACHE_PATH = os.path.join(BASE, "work", "subtitles_full_cache.json")

FA_RE = re.compile(r"[\u0600-\u06FF]")
TS_RE = re.compile(r"<\d{2}:\d{2}\.\d{2,3}>")
TAG_RE = re.compile(r"\{[a-zA-Z0-9_]+\}|<action\s+id=\"[^\"]+\"/>")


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
        "You are an expert Persian (Farsi) video game localizer translating subtitles for "
        "'Revenge of the Savage Planet' (sci-fi comedy adventure).\n"
        "Follow these STRICT rules:\n"
        "1. Use natural, idiomatic, witty Persian matching the exact SPEAKER inferred from the key prefix:\n"
        "   - VO_EKO_*: Upbeat, witty, warm, slightly snarky conversational Tehran Persian (use «تو»).\n"
        "   - VO_SLAPPI_* / VO_SLAPPIBOT_*: Theatrical, pompous, smugly polite formal Persian.\n"
        "   - VO_TWEED_*: Hyper-confident, chaotic corporate bro.\n"
        "   - VO_SHAMA_*: Over-the-top hype influencer guru.\n"
        "   - VO_GUNTHER_*: Cold, bureaucratic corporate executive.\n"
        "   - SUB_ADVERT_*: Slick, humorous sci-fi commercial/corporate PR Persian.\n"
        "2. Always use proper Persian ZWNJ (نیم‌فاصله U+200C) in verbs/plurals/compounds (می‌کند، توانایی‌ها، نمی‌شه).\n"
        "3. PRESERVE ALL timestamps (<00:00.00>, <00:02.195>), placeholders ({0}, {name}), "
        "inline tags (<action id=\"...\"/>), and line breaks (\\n) EXACTLY as in the source.\n"
        "4. Use this exact whole-game glossary consistently:\n"
        + json.dumps(gloss["glossary"], ensure_ascii=False)
        + "\n5. Return ONLY a valid JSON object mapping each input key to its Persian translation string. "
        "Do NOT omit any key. Do NOT include markdown fences or commentary."
    )


def call_gemini_json(tokens, sys_prompt, batch_items, worker_idx):
    url = "https://generativelanguage.googleapis.com/v1/interactions"
    models = ["gemini-3.5-flash-lite", "gemini-helium", "gemini-3.1-flash-lite"]
    payload_input = {k: v for k, v in batch_items}
    user_msg = "Translate these game subtitle entries into Persian JSON:\n" + json.dumps(payload_input, ensure_ascii=False)

    last_err = None
    for rnd in range(4):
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
                            "generation_config": {"temperature": 0.35},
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
                        if isinstance(parsed, dict) and len(parsed) >= len(batch_items) * 0.8:
                            return parsed, f"{model}/k{idx+1}"
                        last_err = f"{model}/k{idx+1} incomplete JSON ({len(parsed)}/{len(batch_items)})"
                    else:
                        last_err = f"{model}/k{idx+1} HTTP {r.status_code}: {r.text[:140]}"
                except Exception as e:
                    last_err = f"{model}/k{idx+1} {type(e).__name__}: {str(e)[:120]}"
        time.sleep(8)
    raise RuntimeError(f"Batch failed after retries: {last_err}")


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

    # Current translated keys in fr_ca_ch1.json
    fa_map = {}
    for ns in fa_doc["namespaces"]:
        if ns["namespace"] == "DTB_VoiceOver_ScriptLines_Subtitles":
            for k in ns["keys"]:
                fa_map[k["key"]] = k["value"]

    todo = []
    for ns in en_doc["namespaces"]:
        if ns["namespace"] == "DTB_VoiceOver_ScriptLines_Subtitles":
            for k in ns["keys"]:
                key, val = k["key"], k["value"]
                if not val.strip():
                    continue
                if FA_RE.search(fa_map.get(key, "")) or key in cache:
                    continue
                todo.append((key, val))

    print(f"Cached: {len(cache)} | Remaining to translate: {len(todo)}", flush=True)
    sys_prompt = build_system_prompt(gloss)
    state = {"ti": 0}
    batch_size = 35
    # Separate very long SUB_ADVERT timed transcripts into smaller batches so JSON stays crisp
    short_todo = [(k, v) for k, v in todo if len(v) < 350]
    long_todo = [(k, v) for k, v in todo if len(v) >= 350]

    batches = []
    for i in range(0, len(short_todo), batch_size):
        batches.append(short_todo[i:i + batch_size])
    for i in range(0, len(long_todo), 6):
        batches.append(long_todo[i:i + 6])

    from concurrent.futures import ThreadPoolExecutor, as_completed
    import threading
    lock = threading.Lock()
    t0 = time.time()
    done_cnt = 0

    def run_batch(bi, batch):
        parsed, used = call_gemini_json(tokens, sys_prompt, batch, bi % len(tokens))
        kept = 0
        with lock:
            for k, src in batch:
                val = parsed.get(k)
                if isinstance(val, str) and val.strip():
                    if sorted(TAG_RE.findall(src)) == sorted(TAG_RE.findall(val)):
                        cache[k] = val
                        kept += 1
            with open(CACHE_PATH, "w", encoding="utf-8") as f:
                json.dump(cache, f, ensure_ascii=False, indent=2)
            total_now = len(cache)
        return bi, used, kept, len(batch), total_now

    with ThreadPoolExecutor(max_workers=len(tokens)) as ex:
        futs = [ex.submit(run_batch, bi, b) for bi, b in enumerate(batches, 1)]
        for fut in as_completed(futs):
            bi, used, kept, bsz, total_now = fut.result()
            done_cnt += 1
            print(f"  [{done_cnt:2d}/{len(batches)}] Batch {bi:2d} [{used}] -> kept {kept}/{bsz} (total cached: {total_now})", flush=True)

    # Apply cache to fr_ca_ch1.json
    applied = 0
    for ns in fa_doc["namespaces"]:
        if ns["namespace"] == "DTB_VoiceOver_ScriptLines_Subtitles":
            for k in ns["keys"]:
                if not FA_RE.search(k["value"]) and k["key"] in cache:
                    k["value"] = cache[k["key"]]
                    applied += 1

    with open(FR_JSON, "w", encoding="utf-8") as f:
        json.dump(fa_doc, f, ensure_ascii=False, indent=2)

    print(f"\nDONE in {time.time()-t0:.1f}s! Applied {applied} newly translated subtitles into fr_ca_ch1.json!")
    # Re-run Vazirmatn glyph verification + BiDi RLM polish + repack ROTSP_Persian_Ch1_P.pak
    subprocess.check_call([sys.executable, os.path.join(BASE, "scripts", "apply_vazir_and_rtl.py")])


if __name__ == "__main__":
    main()
