#!/usr/bin/env python3
"""
AAA Persian voice-acting pass using gemini-3.8-flash-tts!
Every single line gets custom emotion, adventure energy, comedic timing,
and authentic colloquial Tehran Persian acting direction + inline vocal bursts
(<short pause>, <gasp>, <laugh>, <sigh>, <chuckle>).
Reads the Gemini API token from C:/Click/tempenv.env (never prints or logs the secret).
"""
import base64
import json
import os
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
import soundfile as sf
from google import genai

BASE = r"C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod"
ENV_PATH = r"C:\Click\tempenv.env"
MANIFEST_PATH = os.path.join(BASE, "work", "ch1_voice_manifest.json")
OUT_24K = os.path.join(BASE, "work", "voice_gemini_acted_24k")
OUT_48K = os.path.join(BASE, "work", "voice_gemini_acted_48k")
MAP_PATH = os.path.join(BASE, "work", "ch1_wwise_wem_map.json")
XML_PATH = os.path.join(BASE, "work", "ch1_wwise_sources.wsources")

os.makedirs(OUT_24K, exist_ok=True)
os.makedirs(OUT_48K, exist_ok=True)


def load_gemini_tokens(path: str):
    tokens = []
    with open(path, encoding="utf-8") as f:
        lines = [l.strip() for l in f]
    for i, line in enumerate(lines):
        if "gemini" in line.lower() or "gemeni" in line.lower():
            if "=" in line:
                val = line.split("=", 1)[1].strip()
                if len(val) > 20 and val not in tokens:
                    tokens.append(val)
                    continue
            for j in range(i + 1, len(lines)):
                if lines[j] and not lines[j].startswith("#"):
                    if len(lines[j]) > 20 and lines[j] not in tokens:
                        tokens.append(lines[j])
                    break
    if not tokens:
        raise RuntimeError("Could not find Gemini tokens in " + path)
    # Reverse so the newest ('gemeni token next') is tried first
    tokens.reverse()
    return tokens


# Per-line AAA acting direction: (voice, acting_style, acted_transcript)
ACTING = {
    "VO_EKO_M01_A3E1_FirstSlitherflySpawn_01": (
        "Kore",
        "startled, curious, amused sci-fi adventure game AI companion in vivid natural Tehran Persian, rising disbelief",
        "اون... <short pause> اون تکه سنگ الان یه حشره به دنیا آورد؟ <gasp>",
    ),
    "VO_EKO_M01_A3E1_NearChest_01": (
        "Kore",
        "excited treasure-hunter energy, bubbly adventurous sci-fi game AI companion in natural Tehran Persian",
        "اوه! <short pause> یه جعبه تدارکات دیگه! برو یه نگاهی بنداز.",
    ),
    "VO_EKO_M01_A3E1_SlitherflyAmbushComplete_01": (
        "Kore",
        "triumphant, pumped-up celebratory game companion after winning a fight, natural lively Tehran Persian",
        "ایول! <laugh> حالا که خطر رفع شد، جعبه تدارکات باز شد!",
    ),
    "VO_EKO_M01_A3E1_SlitherflyAmbushStart_01": (
        "Kore",
        "urgent, adrenaline-fueled combat callout, fast tense adventurous energy in natural Tehran Persian",
        "<gasp> کمینه! از این جعبه ارزشمند دفاع کن!",
    ),
    "VO_EKO_M01_A3E1_Wave1and2_Defeated_01": (
        "Kore",
        "blown away, cheeky, sarcastic joy of a witty sci-fi game companion in vivid Tehran Persian",
        "<gasp> وای خدای من! زنده موندی! <laugh> دیگه معجزه‌ها هیچ‌وقت تموم نمی‌شن.",
    ),
    "VO_EKO_M01_A3E1_Wave2_Start_01": (
        "Kore",
        "playfully grossed-out yet curious explorer tone, adventurous sci-fi AI in natural Tehran Persian",
        "اوه، لابد فصل تخم‌ریزیه! <short pause> حس می‌کنی هوا چقدر مرطوبه؟",
    ),
    "VO_EKO_M01_A3E2_EnterZone_01": (
        "Kore",
        "intrigued, slightly thrilled explorer spotting danger ahead, natural lively Tehran Persian",
        "اوه، یکی دیگه از اون درخت‌های گوشت‌خوار جلوتره!",
    ),
    "VO_EKO_M01_A3E2_OpenDoor_01": (
        "Kore",
        "sneaky, relieved, playful adventure vibe like sneaking past a sleeping monster, natural Tehran Persian",
        "و... <short pause> خوابید! بزن بریم!",
    ),
    "VO_EKO_M01_A3E3_FirstSlimeSpawn_01": (
        "Kore",
        "bewildered, humorous disbelief, light comedic pause, natural Tehran Persian",
        "اون... <short pause> یه دسرِ چشم‌داره؟",
    ),
    "VO_EKO_M01_A3E3_SlimeSplit_01": (
        "Kore",
        "urgent, slightly frantic, funny warning during combat in fast natural Tehran Persian",
        "دیگه بهش شلیک نکن! <short pause> فقط داری بدترش می‌کنی!",
    ),
    "VO_EKO_M01_A3E4_EnterTree_01": (
        "Kore",
        "determined, optimistic, ready-to-climb adventure game spirit in natural Tehran Persian",
        "حالا یه راهی برای بالا رفتن پیدا کنیم!",
    ),
    "VO_EKO_M01_A3E4_SeeShooterPlant_01": (
        "Kore",
        "grossed-out, surprised comedy reaction, lively natural Tehran Persian",
        "اون چیه دیگه؟ <gasp> اه! تف می‌کنه!",
    ),
    "VO_EKO_M01_A3E4_SeeTree_01": (
        "Kore",
        "awestruck, breathless wonder looking up at a massive alien tree, cinematic adventure Persian",
        "<gasp> عجب درختِ غول‌پیکریه!",
    ),
    "VO_EKO_M01_A3E5_HippoDefeated_01": (
        "Kore",
        "goofy dramatic victory line followed by embarrassed playful self-critique, natural Tehran Persian",
        "همون پایین بمون، موجود بدِ بد! <short pause> <sigh> واقعاً باید روی جمله‌بندی‌هام کار کنم.",
    ),
    "VO_EKO_M01_A3E5_HippoReveal_01": (
        "Kore",
        "thrilled boss-encounter reveal, energetic helpful tactical reminder in lively Tehran Persian",
        "اونجاست! چقدر بزرگ و آبداره! <short pause> یادت باشه قبل از گرفتن باید اول گیجش کنی!",
    ),
    "VO_EKO_M01_A3E5_ReachPlateau2_QuestStarted_01": (
        "Kore",
        "focused, playful scout tone, building anticipation for the hunt, natural Tehran Persian",
        "خب، موجودی که لازم داریم همین نزدیکی‌هاست... <short pause> چشمت تیز باشه و شیشه‌ی کلاهت تمیز!",
    ),
    "VO_EKO_M01_A3E5_ReachPlateau_01": (
        "Kore",
        "warm, peaceful wonder admiring a scenic alien marsh on an adventure, soft smiling Tehran Persian",
        "<sigh> عجب جای قشنگیه! چه منظره‌ای! یه مرداب کوچیک و آروم.",
    ),
    "VO_EKO_M01_A3E5_Wave1_01": (
        "Kore",
        "sharp alert combat callout, urgent adventurous tension in natural Tehran Persian",
        "داره درخواست کمک می‌کنه!",
    ),
    "VO_EKO_M01_A3E5_Wave2_01": (
        "Kore",
        "quick excited lookout warning pointing upward, natural Tehran Persian",
        "اون بالا! چند تا اسلیترفلای!",
    ),
    "VO_EKO_M01_A3E9_BeetleReveal_01": (
        "Kore",
        "deadpan, dark comedic ominous drop, sarcastic sci-fi companion in natural Tehran Persian",
        "و... می‌خوان ما را بکشن...",
    ),
    "VO_EKO_M01_A3E9_EnterCave_01": (
        "Kore",
        "dry sarcastic irony while entering a spooky cave, warm playful Tehran Persian",
        "مرطوب، تاریک و پر از چاله‌های اسید... <short pause> خیلی دلنشینه!",
    ),
    "VO_EKO_M01_A3E9_FirstBeetle_01": (
        "Kore",
        "grossed-out curiosity turning into energetic action directive, vivid Tehran Persian",
        "پوسته‌شو ببین... این دیگه چیه؟ چندشه! <short pause> با شلاق بکنش!",
    ),
    "VO_EKO_M01_Explore_LandOnMushroomPlatformAboveSwamp_01": (
        "Kore",
        "chirpy, nerdy, hyper-enthusiastic playful AI companion rambling joyfully, natural Tehran Persian",
        "۱۹ تا! ۱۹ تا سکوی قارچی! تو که داری می‌گردی، من می‌شمارم. عاشق شمردنم! <short pause> ببین؟ ۱ گیاه، ۲ گیاه، ۳ گیاه...",
    ),
    "VO_EKO_Craft_SurveyIconTagger_01": (
        "Kore",
        "playfully teasing, sarcastic chuckle, natural colloquial Tehran Persian",
        "<laugh> واقعاً که چه اسم باکلاسی!",
    ),
    "VO_EKO_Creature_AlphaPufferExploding_01": (
        "Kore",
        "suspenseful playful countdown exploding into dramatic energy, natural Tehran Persian",
        "سه... <short pause> دو... <short pause> یک... <short pause> بوم!",
    ),
    "SUB_ADVERT_Alta_00_GameIntro_Opening": (
        "Aoede",
        "polished, glossy, overly cheerful sci-fi mega-corporation VP delivering a slick futuristic promo speech in crisp formal Persian with dramatic corporate flair",
        "سلام! <short pause> نام من ایوا پدانتیکا است، معاون بخش تازه‌ای از بزرگ‌ترین شرکت جهان: آلتا اینترگلوبال! <short pause> به پیش و رو به بالا!",
    ),
    "VO_EKO_PlayerRespawnAfterDeath_02": (
        "Kore",
        "empathetic yet cheeky, wincing playfully after player respawned, natural Tehran Persian",
        "<sigh> خب، حتماً حس خیلی ناخوشایندی داشته.",
    ),
    "VO_EKO_PlayerRespawnAfterDeath_03": (
        "Kore",
        "bouncy upbeat game-show comeback energy, cheerful natural Tehran Persian",
        "و... <short pause> برگشتیم!",
    ),
    "VO_EKO_CaptureCreature_Generic_01": (
        "Kore",
        "gleeful, mischievous, triumphant victory energy after capturing a creature, natural Tehran Persian",
        "و... مستقیم رفت سمت پایگاه! <laugh> دیگه صبرم تموم شده مثل یه پینیاتای تپل بازش کنم!",
    ),
    "VO_EKO_CaptureCreature_Generic_02": (
        "Kore",
        "warm, proud, approving explorer mentor tone, natural Tehran Persian",
        "آفرین! عجب نمونه‌ی خوبی.",
    ),
    "VO_EKO_CaptureCreature_Generic_03": (
        "Kore",
        "sassy, playful action-hero one-liner, upbeat natural Tehran Persian",
        "امروز نه، هیولا!",
    ),
    "VO_EKO_CaptureCreature_Generic_04": (
        "Kore",
        "snappy, triumphant, energetic game callout, natural Tehran Persian",
        "بوم! مستقیم رفت خونه.",
    ),
    "VO_EKO_CaptureCreature_Generic_05": (
        "Kore",
        "quick excited celebratory shout, natural Tehran Persian",
        "گرفتمش!",
    ),
    "VO_EKO_TryExitHabitat_NeedToWatchVideo_Generic_03": (
        "Kore",
        "helpful, gently insistent friendly AI reminder, warm natural Tehran Persian",
        "یه ویدیو هست که اول باید ببینیش!",
    ),
    "VO_EKO_TryExitHabitat_NeedToWatchVideo_Generic_02": (
        "Kore",
        "playfully firm yet conspiratorial wink-wink tone, natural colloquial Tehran Persian",
        "نه! نمی‌تونم بذارم بری. <short pause> باید اون ویدیو را ببینیم... یا حداقل شروعش کنی و ردش کنی.",
    ),
    "VO_EKO_BaseEvent_VerminInfestation_ClearedAllVermin_01": (
        "Kore",
        "relieved, dusting hands off with witty dry humor after cleaning a mess, natural Tehran Persian",
        "<sigh> خب، فکر کنم آخرینش هم رفت. همه‌چیز دوباره برق می‌زنه... <short pause> یا حداقل به کثیفی قبل نیست.",
    ),
}


def resample_2x(wav: np.ndarray) -> np.ndarray:
    n = len(wav)
    return np.interp(np.linspace(0, n - 1, n * 2), np.arange(n), wav).astype(np.float32)


def synth_one(tokens: list, item: dict):
    import requests
    key = item["key"]
    speaker = item["speaker"]
    fa_text = item["fa_text"]
    voice, style, acted_text = ACTING.get(
        key,
        ("Kore", "vivid, warm, witty sci-fi adventure game companion in natural Tehran Persian", fa_text),
    )
    p24 = os.path.join(OUT_24K, f"{key}.wav")
    p48 = os.path.join(OUT_48K, f"{key}.wav")
    used_model = "cached"

    if not os.path.exists(p24) or os.path.getsize(p24) < 1000:
        url = "https://generativelanguage.googleapis.com/v1beta/interactions"
        models = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts"]
        success = False
        last_err = None
        for round_idx in range(3):
            for model in models:
                for ti, api_key in enumerate(tokens):
                    headers = {"x-goog-api-key": api_key, "Content-Type": "application/json"}
                    payload = {
                        "model": model,
                        "input": [{
                            "type": "user_input",
                            "content": [{
                                "type": "text",
                                "text": acted_text,
                                "annotations": [{"type": "speech_metadata", "style": style}],
                            }],
                        }],
                        "response_format": {"type": "audio"},
                        "generation_config": {"speech_config": [{"voice": voice}]},
                    }
                    try:
                        r = requests.post(url, headers=headers, json=payload, timeout=(10, 45))
                        if r.status_code == 200:
                            data = r.json()
                            b64 = None
                            for step in data.get("steps", []):
                                if step.get("type") == "model_output":
                                    for c in step.get("content", []):
                                        if c.get("type") == "audio" and c.get("data"):
                                            b64 = c["data"]
                            if not b64:
                                raise RuntimeError("No audio in response")
                            with open(p24, "wb") as f:
                                f.write(base64.b64decode(b64))
                            used_model = f"{model} (key#{ti+1})"
                            success = True
                            break
                        last_err = f"{model}/key#{ti+1} HTTP {r.status_code}: {r.text[:140]}"
                        if r.status_code == 429:
                            continue
                    except Exception as e:
                        last_err = f"{model}/key#{ti+1} {type(e).__name__}: {str(e)[:100]}"
                if success:
                    break
            if success:
                break
            print(f"    all slots busy for {key} (round {round_idx+1}); waiting 22s for RPM reset...", flush=True)
            time.sleep(22)
        if not success:
            raise RuntimeError(f"Failed {key}: {last_err}")

    wav24, sr = sf.read(p24, dtype="float32")
    if wav24.ndim > 1:
        wav24 = wav24[:, 0]
    dur = len(wav24) / float(sr)
    peak = float(np.max(np.abs(wav24))) if len(wav24) else 0.0
    sf.write(p48, resample_2x(wav24) if sr == 24000 else wav24, 48000, subtype="PCM_16")

    return {
        "key": key,
        "speaker": speaker,
        "voice": f"{used_model} / {voice} (acted)",
        "style": style,
        "fa_text": fa_text,
        "duration_sec": round(dur, 3),
        "peak_raw": round(peak, 4),
        "wav_24k": p24,
        "wav_48k": p48,
    }


def main():
    tokens = load_gemini_tokens(ENV_PATH)
    print(f"Loaded {len(tokens)} Gemini API tokens (newest first).", flush=True)
    with open(MANIFEST_PATH, encoding="utf-8") as f:
        old_manifest = json.load(f)

    # Seed the 2 already-approved test WAVs so we save quota & time
    import shutil
    for k, src in {
        "VO_EKO_M01_A3E1_Wave1and2_Defeated_01": os.path.join(BASE, "work", "voice_gemini_test", "EKO_Wave1and2_Defeated.wav"),
        "SUB_ADVERT_Alta_00_GameIntro_Opening": os.path.join(BASE, "work", "voice_gemini_test", "EVA_Alta_Intro_Opening.wav"),
    }.items():
        dst = os.path.join(OUT_24K, f"{k}.wav")
        if os.path.exists(src) and not os.path.exists(dst):
            shutil.copy2(src, dst)

    t0 = time.time()
    results_by_key = {}
    for idx, item in enumerate(old_manifest, 1):
        res = synth_one(tokens, item)
        results_by_key[res["key"]] = res
        print(f"  [{idx:2d}/{len(old_manifest)}] OK {res['key']} [{res['voice']}] -> {res['duration_sec']:.2f}s", flush=True)
        if not res["voice"].startswith("cached"):
            time.sleep(0.5)

    new_manifest = [results_by_key[item["key"]] for item in old_manifest]
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(new_manifest, f, ensure_ascii=False, indent=2)

    with open(MAP_PATH, encoding="utf-8") as f:
        wmap = json.load(f)
    for entry in wmap:
        if entry["key"] in results_by_key:
            entry["wav_48k"] = results_by_key[entry["key"]]["wav_48k"]
            entry["duration_sec"] = results_by_key[entry["key"]]["duration_sec"]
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

    total_dur = sum(x["duration_sec"] for x in new_manifest)
    print(f"\nDONE! Generated all {len(new_manifest)} AAA-acted Gemini 3.8 Flash TTS lines ({total_dur:.1f}s) in {time.time()-t0:.1f}s!")


if __name__ == "__main__":
    main()
