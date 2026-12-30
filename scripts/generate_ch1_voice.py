#!/usr/bin/env python3
"""
Generate Chapter 1 Persian voice-over WAVs using tiny-ava v2 (Mana voice, id=2).
Produces:
  - 24 kHz mono PCM16 WAVs (native tiny-ava v2 output)
  - 48 kHz mono PCM16 WAVs (exact game Wwise sample rate)
  - work/ch1_voice_manifest.json
"""
import json
import os
import time
import numpy as np
import onnxruntime as ort
import soundfile as sf

BASE = r"C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod"
CFG_PATH = os.path.join(BASE, "models", "tiny-ava", "onnx", "tiny-ava-v2.json")
ONNX_PATH = os.path.join(BASE, "models", "tiny-ava", "onnx", "tiny-ava-v2.onnx")
OUT_24K = os.path.join(BASE, "work", "voice_ch1_24k")
OUT_48K = os.path.join(BASE, "work", "voice_ch1_48k")
MANIFEST_PATH = os.path.join(BASE, "work", "ch1_voice_manifest.json")

os.makedirs(OUT_24K, exist_ok=True)
os.makedirs(OUT_48K, exist_ok=True)

with open(CFG_PATH, encoding="utf-8") as f:
    cfg = json.load(f)
SYM2ID = {s: i for i, s in enumerate(cfg["symbols"])}
VOICE_MANA = 2  # Real studio human Persian female voice (Mana)

# Curated Chapter 1 lines with verified Persian IPA (ezafe & vowels exact)
# Format: (vo_key, speaker, fa_text, ipa_string, speed, pitch_range)
LINES = [
    (
        "VO_EKO_M01_A3E1_FirstSlitherflySpawn_01", "EKO",
        "اون... اون تکه سنگ الان یه حشره به دنیا آورد؟",
        "u n … <sp> u n <sp> t e k e <sp> s a n ɡ <sp> a l ɑ n <sp> j e <sp> h a ʃ a r e <sp> b e <sp> d o n j ɑ <sp> ɑ v o r d ?",
        1.0, 1.08,
    ),
    (
        "VO_EKO_M01_A3E1_NearChest_01", "EKO",
        "اوه، یه جعبه تدارکات دیگه! برو یه نگاهی بنداز.",
        "o h , <sp> j e <sp> dʒ a ʔ b e <sp> t a d ɑ r o k ɑ t e <sp> d i ɡ e ! <sp> b o r o <sp> j e <sp> n e ɡ ɑ h i <sp> b e n d ɑ z .",
        1.02, 1.08,
    ),
    (
        "VO_EKO_M01_A3E1_SlitherflyAmbushComplete_01", "EKO",
        "ایول! حالا که خطر رفع شد، جعبه تدارکات باز شد!",
        "e j v a l ! <sp> h ɑ l ɑ <sp> k e <sp> x a t a r <sp> r a f ʔ <sp> ʃ o d , <sp> dʒ a ʔ b e <sp> t a d ɑ r o k ɑ t <sp> b ɑ z <sp> ʃ o d !",
        1.02, 1.1,
    ),
    (
        "VO_EKO_M01_A3E1_SlitherflyAmbushStart_01", "EKO",
        "کمینه! از این جعبه ارزشمند دفاع کن!",
        "k a m i n e ! <sp> a z <sp> i n <sp> dʒ a ʔ b e j e <sp> a r z e ʃ m a n d <sp> d e f ɑ ʔ <sp> k o n !",
        1.05, 1.1,
    ),
    (
        "VO_EKO_M01_A3E1_Wave1and2_Defeated_01", "EKO",
        "وای خدای من! زنده موندی! دیگه معجزه‌ها هیچ‌وقت تموم نمی‌شن.",
        "v ɑ j <sp> x o d ɑ j e <sp> m a n ! <sp> z e n d e <sp> m u n d i ! <sp> d i ɡ e <sp> m o ʔ dʒ e z e h ɑ <sp> h i tʃ v a q t <sp> t a m u m <sp> n e m i ʃ a n .",
        1.0, 1.1,
    ),
    (
        "VO_EKO_M01_A3E1_Wave2_Start_01", "EKO",
        "اوه، لابد فصل تخم‌ریزیه! حس می‌کنی هوا چقدر مرطوبه؟",
        "o h , <sp> l ɑ b o d <sp> f a s l e <sp> t o x m r i z i j e ! <sp> h e s <sp> m i k o n i <sp> h a v ɑ <sp> tʃ e q a d r <sp> m a r t u b e ?",
        1.0, 1.08,
    ),
    (
        "VO_EKO_M01_A3E2_EnterZone_01", "EKO",
        "اوه، یکی دیگه از اون درخت‌های گوشت‌خوار جلوتره!",
        "o h , <sp> j e k i <sp> d i ɡ e <sp> a z <sp> u n <sp> d e r a x t h ɑ j e <sp> ɡ u ʃ t x ɑ r <sp> dʒ e l o t a r e !",
        1.02, 1.08,
    ),
    (
        "VO_EKO_M01_A3E2_OpenDoor_01", "EKO",
        "و... خوابید! بزن بریم!",
        "v a … <sp> x ɑ b i d ! <sp> b e z a n <sp> b e r i m !",
        1.05, 1.1,
    ),
    (
        "VO_EKO_M01_A3E3_FirstSlimeSpawn_01", "EKO",
        "اون... یه دسرِ چشم‌داره؟",
        "u n … <sp> j e <sp> d e s e r e <sp> tʃ e ʃ m d ɑ r e ?",
        0.96, 1.08,
    ),
    (
        "VO_EKO_M01_A3E3_SlimeSplit_01", "EKO",
        "دیگه بهش شلیک نکن! فقط داری بدترش می‌کنی!",
        "d i ɡ e <sp> b e h e ʃ <sp> ʃ e l i k <sp> n a k o n ! <sp> f a q a t <sp> d ɑ r i <sp> b a d t a r e ʃ <sp> m i k o n i !",
        1.06, 1.1,
    ),
    (
        "VO_EKO_M01_A3E4_EnterTree_01", "EKO",
        "حالا یه راهی برای بالا رفتن پیدا کنیم!",
        "h ɑ l ɑ <sp> j e <sp> r ɑ h i <sp> b a r ɑ j e <sp> b ɑ l ɑ <sp> r a f t a n <sp> p e j d ɑ <sp> k o n i m !",
        1.02, 1.06,
    ),
    (
        "VO_EKO_M01_A3E4_SeeShooterPlant_01", "EKO",
        "اون چیه دیگه؟ اه! تف می‌کنه!",
        "u n <sp> tʃ i j e <sp> d i ɡ e ? <sp> a h ! <sp> t o f <sp> m i k o n e !",
        1.05, 1.1,
    ),
    (
        "VO_EKO_M01_A3E4_SeeTree_01", "EKO",
        "عجب درختِ غول‌پیکریه!",
        "a dʒ a b <sp> d e r a x t e <sp> q u l p e j k a r i j e !",
        0.98, 1.08,
    ),
    (
        "VO_EKO_M01_A3E5_HippoDefeated_01", "EKO",
        "همون پایین بمون، موجود بدِ بد!... واقعاً باید روی جمله‌بندی‌هام کار کنم.",
        "h a m u n <sp> p ɑ j i n <sp> b e m u n , <sp> m o dʒ u d e <sp> b a d e <sp> b a d ! … <sp> v ɑ q e a n <sp> b ɑ j a d <sp> r u j e <sp> dʒ o m l e b a n d i h ɑ m <sp> k ɑ r <sp> k o n a m .",
        1.0, 1.08,
    ),
    (
        "VO_EKO_M01_A3E5_HippoReveal_01", "EKO",
        "اونجاست! چقدر بزرگ و آبداره! یادت باشه قبل از گرفتن باید اول گیجش کنی!",
        "u n dʒ ɑ s t ! <sp> tʃ e q a d r <sp> b o z o r ɡ <sp> o <sp> ɑ b d ɑ r e ! <sp> j ɑ d e t <sp> b ɑ ʃ e <sp> q a b l <sp> a z <sp> ɡ e r e f t a n <sp> b ɑ j a d <sp> a v v a l <sp> ɡ i dʒ e ʃ <sp> k o n i !",
        1.02, 1.08,
    ),
    (
        "VO_EKO_M01_A3E5_ReachPlateau2_QuestStarted_01", "EKO",
        "خب، موجودی که لازم داریم همین نزدیکی‌هاست... چشمت تیز باشه و شیشه‌ی کلاهت تمیز!",
        "x o b , <sp> m o dʒ u d i <sp> k e <sp> l ɑ z e m <sp> d ɑ r i m <sp> h a m i n <sp> n a z d i k i h ɑ s t … <sp> tʃ e ʃ m e t <sp> t i z <sp> b ɑ ʃ e <sp> o <sp> ʃ i ʃ e j e <sp> k o l ɑ h e t <sp> t a m i z !",
        1.0, 1.08,
    ),
    (
        "VO_EKO_M01_A3E5_ReachPlateau_01", "EKO",
        "عجب جای قشنگیه! چه منظره‌ای! یه مرداب کوچیک و آروم.",
        "a dʒ a b <sp> dʒ ɑ j e <sp> q a ʃ a n ɡ i j e ! <sp> tʃ e <sp> m a n z a r e j i ! <sp> j e <sp> m o r d ɑ b e <sp> k u tʃ i k <sp> o <sp> ɑ r u m .",
        0.96, 1.06,
    ),
    (
        "VO_EKO_M01_A3E5_Wave1_01", "EKO",
        "داره درخواست کمک می‌کنه!",
        "d ɑ r e <sp> d a r x ɑ s t e <sp> k o m a k <sp> m i k o n e !",
        1.06, 1.1,
    ),
    (
        "VO_EKO_M01_A3E5_Wave2_01", "EKO",
        "اون بالا! چند تا اسلیترفلای!",
        "u n <sp> b ɑ l ɑ ! <sp> tʃ a n d <sp> t ɑ <sp> e s l i t e r f l ɑ j !",
        1.06, 1.1,
    ),
    (
        "VO_EKO_M01_A3E9_BeetleReveal_01", "EKO",
        "و می‌خوان ما را بکشن...",
        "v a <sp> m i x ɑ n <sp> m ɑ <sp> r ɑ <sp> b e k o ʃ a n …",
        0.95, 1.06,
    ),
    (
        "VO_EKO_M01_A3E9_EnterCave_01", "EKO",
        "مرطوب، تاریک و پر از چاله‌های اسید... خیلی دلنشینه!",
        "m a r t u b , <sp> t ɑ r i k <sp> o <sp> p o r <sp> a z <sp> tʃ ɑ l e h ɑ j e <sp> a s i d … <sp> x e j l i <sp> d e l n e ʃ i n e !",
        0.98, 1.08,
    ),
    (
        "VO_EKO_M01_A3E9_FirstBeetle_01", "EKO",
        "پوسته‌شو ببین... این دیگه چیه؟ چندشه! با شلاق بکنش!",
        "p u s t a ʃ o <sp> b e b i n … <sp> i n <sp> d i ɡ e <sp> tʃ i j e ? <sp> tʃ a n d e ʃ e ! <sp> b ɑ <sp> ʃ a l l ɑ q <sp> b e k a n e ʃ !",
        1.04, 1.1,
    ),
    (
        "VO_EKO_M01_Explore_LandOnMushroomPlatformAboveSwamp_01", "EKO",
        "۱۹ تا! ۱۹ تا سکوی قارچی! تو که داری می‌گردی، من می‌شمارم. عاشق شمردنم! ببین؟ ۱ گیاه، ۲ گیاه، ۳ گیاه...",
        "n u z d a h <sp> t ɑ ! <sp> n u z d a h <sp> t ɑ <sp> s a k k u j e <sp> q ɑ r tʃ i ! <sp> t o <sp> k e <sp> d ɑ r i <sp> m i ɡ a r d i , <sp> m a n <sp> m i ʃ m ɑ r a m . <sp> ɑ ʃ e q e <sp> ʃ o m o r d a n a m ! <sp> b e b i n ? <sp> j e k <sp> ɡ i j ɑ h , <sp> d o <sp> ɡ i j ɑ h , <sp> s e <sp> ɡ i j ɑ h …",
        1.02, 1.08,
    ),
    (
        "VO_EKO_Craft_SurveyIconTagger_01", "EKO",
        "واقعاً که چه اسم باکلاسی!",
        "v ɑ q e a n <sp> k e <sp> tʃ e <sp> e s m e <sp> b ɑ k e l ɑ s i !",
        1.02, 1.1,
    ),
    (
        "VO_EKO_Creature_AlphaPufferExploding_01", "EKO",
        "سه... دو... یک... بوم!",
        "s e … <sp> d o … <sp> j e k … <sp> b u m !",
        0.96, 1.1,
    ),
    (
        "SUB_ADVERT_Alta_00_GameIntro_Opening", "EVA_PEDANTICA",
        "سلام! نام من ایوا پدانتیکا است، معاون بخش تازه‌ای از بزرگ‌ترین شرکت جهان: آلتا اینترگلوبال! به پیش و رو به بالا!",
        "s a l ɑ m ! <sp> n ɑ m e <sp> m a n <sp> i v ɑ <sp> p e d ɑ n t i k ɑ <sp> a s t , <sp> m o ɑ v e n e <sp> b a x ʃ e <sp> t ɑ z e j i <sp> a z <sp> b o z o r ɡ t a r i n <sp> ʃ e r k a t e <sp> dʒ a h ɑ n : <sp> ɑ l t ɑ <sp> i n t e r ɡ l o b ɑ l ! <sp> b e <sp> p i ʃ <sp> o <sp> r u <sp> b e <sp> b ɑ l ɑ !",
        0.95, 1.02,
    ),
]


def resample_2x_linear(wav: np.ndarray) -> np.ndarray:
    """Clean 24k -> 48k 2x upsample using numpy linear interpolation (no extra deps)."""
    n = len(wav)
    x_old = np.arange(n, dtype=np.float64)
    x_new = np.linspace(0, n - 1, n * 2, dtype=np.float64)
    return np.interp(x_new, x_old, wav).astype(np.float32)


def main():
    sess = ort.InferenceSession(ONNX_PATH, providers=["CPUExecutionProvider"])
    manifest = []
    total_dur = 0.0
    t_start = time.time()

    for key, speaker, fa_text, ipa_str, speed, pitch_range in LINES:
        raw_syms = ipa_str.split()
        ids = [SYM2ID["<bos>"]]
        missing = []
        for s in raw_syms:
            if s in SYM2ID:
                ids.append(SYM2ID[s])
            else:
                missing.append(s)
        if missing:
            raise ValueError(f"Missing IPA symbols for {key}: {missing}")
        ids.append(SYM2ID["<eos>"])
        stress = [0] * len(ids)

        audio, _ = sess.run(None, {
            "tokens": np.array([ids], dtype=np.int64),
            "stress": np.array([stress], dtype=np.int64),
            "voice": np.array([VOICE_MANA], dtype=np.int64),
            "speed": np.array([speed], dtype=np.float32),
            "pitch_shift": np.array([0.0], dtype=np.float32),
            "pitch_range": np.array([pitch_range], dtype=np.float32),
        })
        wav24 = audio[0].astype(np.float32)
        peak = float(np.max(np.abs(wav24)))
        if peak > 1e-6:
            wav24 = wav24 / peak * 0.92  # headroom for Wwise Vorbis encode
        dur = len(wav24) / 24000.0
        total_dur += dur

        p24 = os.path.join(OUT_24K, f"{key}.wav")
        p48 = os.path.join(OUT_48K, f"{key}.wav")
        sf.write(p24, wav24, 24000, subtype="PCM_16")
        wav48 = resample_2x_linear(wav24)
        sf.write(p48, wav48, 48000, subtype="PCM_16")

        manifest.append({
            "key": key,
            "speaker": speaker,
            "voice": "tiny-ava-v2 / mana (id=2)",
            "fa_text": fa_text,
            "duration_sec": round(dur, 3),
            "peak_raw": round(peak, 4),
            "wav_24k": p24,
            "wav_48k": p48,
        })
        print(f"  OK {key} ({speaker}) -> {dur:.2f}s")

    elapsed = time.time() - t_start
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print(f"\nGenerated {len(manifest)} Persian Mana voice lines: {total_dur:.1f}s total audio in {elapsed:.2f}s ({total_dur/elapsed:.1f}x RT)!")
    print(f"Manifest saved: {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
