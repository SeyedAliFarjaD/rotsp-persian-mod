# Revenge of the Savage Planet Demo — Persian Mod (Chapter 1 Vertical Slice)

A non-destructive Persian (Farsi) text + voice mod for **Revenge of the Savage Planet Demo** (Unreal Engine 5.3, internal project `Towers`).

- **English is 100% untouched.** This mod replaces the **`fr-CA` / `French`** language slot.
- **Unmapped strings cleanly fall back to English.**
- **Font:** Bundled **Vazirmatn v33.003** (`Vazirmatn-UI-SemiBold` & `Vazirmatn-UI-Regular`) with verified `GSUB`/`GPOS` shaping and BiDi RLM (`U+200F`) polish.
- **Voice:** Powered by **Gemini 3.8 Flash TTS / Flash-Lite TTS** (`Kore` for **EKO**, `Aoede` for **Eva Pedantica**) with per-line Tehran-Persian adventure acting & vocal tags (`<gasp>`, `<laugh>`, `<sigh>`, `<short pause>`). *(Legacy `tiny-ava v2` pipeline kept as offline fallback.)*

---

## Install / Uninstall

- **Mod Pak Location:**
  `C:\Program Files (x86)\Steam\steamapps\common\Revenge of the Savage Planet Demo\Windows\Towers\Content\Paks\~mods\ROTSP_Persian_Ch1_P.pak`
- **To Use:** Launch the game on a **DirectX 12**-capable GPU → **Options → Language → French** (`فارسی (Persian)`).
- **To Uninstall:** Delete `ROTSP_Persian_Ch1_P.pak` from `Towers\Content\Paks\~mods\`. Zero original game files are modified.

---

## What Is Included

| Component | Count / Status | Location |
|---|---|---|
| Core UI, Global Menus & Options | Included (`GlobalMenusStringTable`, `UI/OptionsMenu`, `DialogButtons`, `OfficialDemoStringTable`) | `ROTSP_Persian_Ch1_P.pak` |
| Chapter 1 Quests & Tutorials | All `Q100_FindYourHabitat` (7), `Q100_StringTable` (32), `QUEST_100_Substates` (69) | `ROTSP_Persian_Ch1_P.pak` |
| Chapter 1 + Public/Global Subtitles | `Alta_00_GameIntro`, `Alta_01_GettingFired`, **25** `M01` + **ALL 40** `IntroV2` + **ALL 36** `Intro` + **25** Public/Global VO (`Respawn`, `Capture`, `TryExitHabitat`, `BaseEvent` incl. Gunther) — **496 total Persian strings** | `ROTSP_Persian_Ch1_P.pak` |
| Whole-Game Glossary & Speaker Guide | `EKO`, `EVA_PEDANTICA`, `SLAPPI`, `TWEED`, `SHAMA`, `GUNTHER`, `SYSTEM_UI` | `work/glossary_and_speakers.json` |
| Vazirmatn v33.003 Fonts | 3 fallback slots (`NotoKufiArabic-SemiBold`, `NotoNastaliqUrdu-SemiBold`, `NotoNaskhArabicUI-Regular`) | `ROTSP_Persian_Ch1_P.pak` |
| Persian Voice Audio (`Gemini 3.8 TTS`, acted) | **66** lines (Chapter 1 + Public/Global + 30 `IntroV2`) with adventure acting in 24 kHz & 48 kHz mono PCM16 WAV | `voice_ch1_24k/` (`work/voice_gemini_acted_48k/`) |
| Wwise v150 `.wem` Mapping | **66/66** lines → **131** exact verified `Media/French/<XX>/<ID>.wem` paths | `work/ch1_wwise_wem_map.json` |

---

## Packing the Persian Voice Audio into Wwise `.wem`

Because the game uses **Wwise v150 (2023.1.x)** Custom Vorbis `.wem` files:
1. Install **Audiokinetic Wwise Authoring 2023.1.x** (free non-commercial tier).
2. Create a blank Wwise project (`.wproj`) containing the `Vorbis Quality High` Conversion ShareSet.
3. Run:
   ```powershell
   & "C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod\scripts\build_ch1_voice_pak.ps1" -WwiseProject "C:\path\to\BlankProject.wproj"
   ```
   This converts all 51 WAVs → `.wem`, stages them into `Media/French/<XX>/<ID>.wem`, and repacks `ROTSP_Persian_Ch1_P.pak`.

---

## Credits & Licenses
- **TTS:** Powered by `tiny-ava` (Mehdi Allahyari / OncillaAI) — https://huggingface.co/mehdi-hf/tiny-ava (CC BY 4.0)
- **Font:** Vazirmatn by Saber Rastikerdar — https://github.com/rastikerdar/vazirmatn (OFL 1.1)
- **Tools:** `repak` (https://github.com/trumank/repak), `vgmstream` (https://github.com/vgmstream/vgmstream), `fontTools`.
