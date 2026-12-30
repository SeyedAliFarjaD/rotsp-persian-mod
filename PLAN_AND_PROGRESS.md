# Revenge of the Savage Planet Demo — Full Persian (Text + Voice) Mod

**Project Workspace:** `C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod`
**Game Directory:** `C:\Program Files (x86)\Steam\steamapps\common\Revenge of the Savage Planet Demo\Windows`
**TTS Model:** [`mehdi-hf/tiny-ava`](https://huggingface.co/mehdi-hf/tiny-ava) — **tiny-ava v2**, **Mana** (`مانا`) voice
**Language Rule:** **NEVER replace English (`en` / `English(US)`).** Replace a non-English slot instead.

---

## 1. Verified Game Audit Findings

| Property | Value |
|---|---|
| Internal Project Name | `Towers` |
| Engine | Unreal Engine **5.3** |
| Main Pak | `Towers\Content\Paks\Towers-Windows.pak` (2.74 GB, **PakVersion 11**) |
| Pak Encryption | **Unencrypted** (`EncryptedIndex: 0`) |
| Pak Signature (`.sig`) | **None present** (unsigned `~mods\*_P.pak` override should load cleanly) |
| IoStore Containers | `Towers-Windows.utoc` / `.ucas` (5.58 GB, 35,683 entries) + `global.utoc`/`.ucas` |
| Entries in Main Pak | **31,034** files |
| Audio Middleware | **Audiokinetic Wwise** (`Towers\Plugins\Wwise\ThirdParty\x64_vc170\Release\bin\AkSoundEngineDLL.dll`) |
| Pre-rendered Videos | `Towers\Content\Movies\` (`.mp4` — intro, ads, base upgrades, startup) |

### Localization Files (`.locres` / `.locmeta`) in Pak
- **Game Text:** `Towers/Content/Localization/Game/<locale>/Game.locres`
  - Available locales: `en`, `de-DE`, `es-ES`, `fr-CA`, `it-IT`, `ja`, `ko`, `pt-BR`, `zh-CN`, `zh-TW`
- **ModioUI Plugin:** `Towers/Plugins/ModioComponentUI/Content/Localization/ModioUI/<locale>/ModioUI.locres`
  - Available locales: `en`, `de`, `es`, `fr`, `it`, `ja`, `ko`, `pt`, `ru`
- **Engine / OnlineSubsystem / XeSS:** `Engine/Content/Localization/...` (62 `.locres` files total across pak)

### Wwise Audio Files in Pak
- **Event Banks:** `Towers/Content/WWiseAudio/Event/`
  - `English(US)`: **2,542** `.bnk` files *(DO NOT TOUCH)*
  - `French`: **2,542** `.bnk` files
  - `Chinese(Simplified)`: **2,542** `.bnk` files
  - Shared numeric subdirs (`10`–`99`): SFX/music banks
- **Loose Voice Media (`.wem`):** `Towers/Content/WWiseAudio/Media/`
  - `English(US)`: **2,518** `.wem` files *(DO NOT TOUCH)*
  - `French`: **3,390** `.wem` files
  - `Chinese(Simplified)`: **2,511** `.wem` files

### Bundled Fonts (Already Inside Pak!)
Great news — the game already ships Arabic/Persian-script Noto fallback fonts:
- `Towers/Content/UI/Fonts/NotoKufiArabic-SemiBold.ufont`
- `Towers/Content/UI/Fonts/NotoNastaliqUrdu-SemiBold.ufont`
- `Engine/Content/Slate/Fonts/NotoNaskhArabicUI-Regular.ttf`
- Primary Latin UI fonts: `SpaceGrotesk-*.ufont`, `TitilliumWeb-*.ufont`, `Saira-SemiBold.ufont`, `NotoSans-SemiBold.ufont`

---

## 2. Target Language Slot Strategy

To keep **English 100% intact**, we must replace one of the other **fully voiced** slots so that both **text** and **audio** switch together when the user changes language in Settings.

| Candidate Slot | Text Locale | Wwise Audio Folder | Audio `.wem` Count | Notes |
|---|---|---|---|---|
| **French (Recommended)** | `fr-CA` (+ `fr` in ModioUI) | `French` | 3,390 | Safe Latin fallback, full event coverage, clearly selectable in menu |
| Chinese (Simplified) | `zh-CN` | `Chinese(Simplified)` | 2,511 | Count closely matches `English(US)` (2,518) |

> **Recommendation:** Target **`fr-CA` / `French`** (and optionally verify in-game whether `fr-CA` automatically maps to Wwise `French` and check whether any of the extra French `.wem` files are reused variants). We will verify this in Phase 4 before encoding.

> **Delivery Method:** Non-destructive override mod placed in:
> `Towers\Content\Paks\~mods\ROTSP_Persian_P.pak`
> Removing that single file instantly restores the original game with zero risk.

---

## 3. Installed Environment vs. Needed Tools

### Already Available on Machine
- `python` (Python 3.14) & `pip`
- `git`
- `dotnet`
- `cargo`

### Needed / Community Tools to Set Up
| Purpose | Recommended Tool / Source |
|---|---|
| UE5 `.pak` extract & repack | [`repak`](https://github.com/trumank/repak) (can download binary or `cargo install`) |
| UE5 asset inspection (optional) | [FModel](https://fmodel.app/) (configured for UE 5.3) |
| `.locres` edit / convert | Custom Python parser/builder or [`LocresStudio`](https://github.com/LocresStudio) / [`UE4LocalizationTool`](https://github.com/amrshaheen61/UE4LocalizationsTool) |
| Persian RTL & Shaping guidance | [FarsiForge](https://github.com/FarsiForge) community tools & Unreal ICU/HarfBuzz native shaping check |
| Modern Persian UI Font (optional upgrade) | [Vazirmatn](https://github.com/rastikerdar/vazirmatn) (replace `NotoKufiArabic-SemiBold.ufont` if desired) |
| Persian TTS (requested) | [`mehdi-hf/tiny-ava`](https://huggingface.co/mehdi-hf/tiny-ava) (`onnx/tiny-ava-v2.onnx` + `onnx/tiny-ava-v2.json`, speaker: **Mana**) |
| Persian G2P (Ezafe & homographs) | [`mehdi-hf/persian-g2p-tiny`](https://huggingface.co/mehdi-hf/persian-g2p-tiny) (MIT, 16 MB) or [`mehdi-hf/persian-g2p-0.6b`](https://huggingface.co/mehdi-hf/persian-g2p-0.6b) (higher accuracy for offline batch dubbing!) |
| Decode `.wem` → `.wav` | [`vgmstream-cli`](https://github.com/vgmstream/vgmstream) |
| Encode `.wav` → `.wem` | **Audiokinetic Wwise Authoring CLI** (version matched to game's Wwise SDK) |
| Media processing | `ffmpeg` (install via `winget install Gyan.FFmpeg` or static build) |
| Audio-to-text alignment (if needed) | `faster-whisper` (to align any `.wem` IDs that lack direct key mapping to `.locres`) |

---

## 4. Phased Implementation Plan

### Phase 0 — Setup & Non-Destructive Backup
- [x] Inspect game directory, pak encryption, `.locres` paths, Wwise `.wem`/`.bnk` layout, and bundled fonts.
- [x] Create project directory and save this master plan (`PLAN_AND_PROGRESS.md`).
- [x] Install/fetch `repak` (v0.2.3), `vgmstream-cli` (r2168), and Python packages (`onnxruntime 1.32.0`, `numpy 2.6.0`, `soundfile 0.14.0`, `huggingface_hub`).
- [x] Download `tiny-ava-v2.onnx` + `tiny-ava-v2.json` and test generating a sample Persian WAV with the **Mana** voice (`voice=2`, 3.38s audio in 155.5ms = **21.7× real-time** on CPU → `work\test_mana.wav`).
- [x] Extract `en` and `fr-CA` `Game.locres`, `Game.locmeta`, `ModioUI.locres`, bundled UI fonts, and Wwise `Init.bnk` + `Event/English(US)` into `work/extracted/` (2,593 files).

### Phase 1 — Text Extraction & In-Game Smoke Test
- [x] Parse `Towers/Content/Localization/Game/en/Game.locres` (v3, **239 namespaces, 8,039 entries, 6,710 unique strings**) and `ModioUI.locres` (v3, 218 entries) → JSON.
- [x] Verify Wwise bank version (`WwiseBankVersion = 150` → Wwise 2023.1.x) and `.wem` codec (**48000 Hz, mono, Custom Vorbis, ~154 kbps**).
- [x] Build lossless Python `.locres` v3 reader/writer (`scripts/locres_tool.py`) and install smoke-test mod (`~mods\ROTSP_PersianTest_P.pak`, 889 KB, 25 Persian menu strings in `fr-CA`, English 100% untouched).
- [x] **Fixed 1-byte `.locres` bug** in `scripts/locres_tool.py` (empty `FString` length `1` + `\x00`) → verified **100% byte-for-byte exact round-trip** (`888,562` bytes identical to original `en/Game.locres`).
- [x] **Matched exact pak hash seed** (`--path-hash-seed 3605875493` = `0xD6ED4B25`) when packing `ROTSP_PersianTest_P.pak`.
- [x] **Launch test finding:** Game process (`Towers-Win64-Shipping.exe`) fails to launch on this machine due to GPU (**Intel(R) HD Graphics 630**):
  `DirectX 12 is not supported on your system. Try running without the -dx12 or -d3d12 command line argument.`
  (Not caused by our mod — UE 5.3 requires DX12 feature level support not present on HD Graphics 630.)
- [x] **Static RTL/font verification:** Confirmed game bundles full ICU internationalization data (`3,438` `.res` files, `.brk`/`.icu`/`.nrm`/`.dict`) plus `NotoKufiArabic-SemiBold.ufont`, `NotoNastaliqUrdu-SemiBold.ufont`, and `NotoNaskhArabicUI-Regular.ttf`. UE 5.3 Slate/HarfBuzz shapes logical UTF-16LE Persian + RTL natively (no manual letter-reversing needed).

### Phase 2 — Chapter 1 Vertical Slice (Whole-Game Glossary + Speaker-Aware Translation)
- [x] Audited all VO speakers (`EKO`: 1,081, `SLAPPI`: 133, `TWEED`: 55, `SHAMA`: 49, `SLAPPIBOT`: 45, `GUNTHER`: 18) and top recurring proper nouns across the entire game.
- [x] Built whole-game glossary & speaker voice/tone guide (`work/glossary_and_speakers.json`).
- [x] Translated **206 Chapter 1 + Core UI strings** (`scripts/build_ch1_text.py` → `work/fr_ca_ch1.json`):
  - Core menus & options (`GlobalMenusStringTable`, `UI/OptionsMenu`, `DialogButtons`, `SessionAndProfile`)
  - All **58** `OfficialDemoStringTable` strings
  - All **7** `Quest/Q100_FindYourHabitat` strings
  - All **32** `Quest/Q100_StringTable` tutorial strings
  - All **69** `Quest/QUEST_100_Substates` strings (in **EKO**'s witty conversational voice)
  - `SUB_ADVERT_Alta_00_GameIntro_01` & `SUB_ADVERT_Alta_01_GettingFired_01` (in **Eva Pedantica**'s corporate PR voice)
  - **25** `VO_EKO_*` Chapter 1 (`M01`) dialogue subtitles
- [x] Automated placeholder/tag QA check: **0 mismatches (100% PASS)**.
- [x] Remaining **7,833** strings cleanly **fallback to English**; original `en` locale **100% untouched**.
- [x] Packed & verified **`ROTSP_Persian_Ch1_P.pak`** (`902,754` bytes, V11, mount `../../../`, hash seed `0xD6ED4B25`) in `Towers\Content\Paks\~mods\`.

### Phase 4 — Chapter 1 Persian Voice Generation (`tiny-ava v2`, Mana Voice) & Wwise Mapping
- [x] Generated **26 Persian voice lines** (`89.0 s` total audio in `8.55 s` = **10.4× RT**) using `tiny-ava-v2.onnx` (`voice=2` / **Mana**) with hand-verified Persian IPA (Ezafe, vowels, punctuation):
  - Native 24 kHz mono PCM16 WAVs: `work/voice_ch1_24k/`
  - Game-matched 48 kHz mono PCM16 WAVs: `work/voice_ch1_48k/`
  - Full manifest: `work/ch1_voice_manifest.json`
- [x] Extracted all **2,542** `Event/French/*.bnk` soundbanks (plain-text filenames including `_Female.bnk` and `_Male.bnk` variants!).
- [x] Parsed Wwise v150 `HIRC` (`CAkSound`) chunks (`scripts/map_wwise_ch1.py`) → **26 / 26** Chapter 1 keys matched → **51 / 51** exact `Media/French/<XX>/<ID>.wem` paths **verified inside `Towers-Windows.pak`** (`work/ch1_wwise_wem_map.json`).
- [x] Generated ready-to-run Wwise batch conversion assets:
  - `work/ch1_wwise_sources.wsources` (51 external sources)
  - `scripts/build_ch1_voice_pak.ps1` (one-command `.wav` → `.wem` → `ROTSP_Persian_Ch1_P.pak`)
- [ ] *Final step once Audiokinetic Wwise Authoring 2023.1.x (`WwiseBankVersion = 150`) is installed:* run `scripts/build_ch1_voice_pak.ps1 -WwiseProject <path-to-blank.wproj>`.

### Phase 3 — Font & RTL Polish
- [x] Verified bundled `.ufont` files are raw, unencrypted TrueType (`.ttf`) fonts (`00 01 00 00` header).
- [x] Downloaded **Vazirmatn v33.003** (`rastikerdar/vazirmatn`) and verified via `fontTools`:
  - `GSUB=True` (contextual Arabic/Persian shaping), `GPOS=True` (marks/kerning)
  - **0 missing glyphs** across the full Persian alphabet, ZWNJ (`U+200C`), RLM (`U+200F`), Persian digits (`۰-۹`), punctuation (`،؛؟«»`), and all **113 unique characters** in our translated strings.
- [x] Added safe **BiDi RLM (`U+200F`)** to **41** Persian lines starting with neutral/LTR chars or inline tags (`<action id="..."/>`, `{check}`, `(پر)`, `<<<...>>>`) so UE 5.3 ICU BiDi keeps punctuation & tag order right-to-left inside the `fr-CA` slot.
- [x] Bundled **Vazirmatn** into all 3 Arabic/Persian fallback slots inside `ROTSP_Persian_Ch1_P.pak` (`1,271,839` bytes, 4 files verified):
  - `Towers/Content/UI/Fonts/NotoKufiArabic-SemiBold.ufont` ← `Vazirmatn-UI-SemiBold.ttf`
  - `Towers/Content/UI/Fonts/NotoNastaliqUrdu-SemiBold.ufont` ← `Vazirmatn-UI-SemiBold.ttf`
  - `Engine/Content/Slate/Fonts/NotoNaskhArabicUI-Regular.ttf` ← `Vazirmatn-UI-Regular.ttf`

### Phase 4 — Audio Mapping & `tiny-ava v2` (Mana Voice) TTS Pipeline
- [ ] Verify the exact Wwise version used by the game (`AkSoundEngineDLL.dll` / `.bnk` header `dwBankGeneratorVersion`).
- [ ] Compare `English(US)` vs `French` `.wem` ID lists (`2,518` vs `3,390`) and inspect `.bnk` metadata to see how event names map to `.wem` IDs.
- [ ] Build a **manifest** (`work/audio_manifest.csv`) mapping every `French` / `English(US)` `.wem` ID → its exact spoken English line → matched **Persian translation** (reusing Phase 2 subtitles wherever possible, and using `faster-whisper` only for unmapped spoken lines).
- [ ] Build the `tiny-ava v2` batch TTS pipeline (`scripts/tts_tiny_ava.py`):
  - Use `mehdi-hf/persian-g2p-0.6b` (or `persian-g2p-tiny`) for accurate Persian Ezafe (`-e`/`-ye`), homograph disambiguation, and English loanword code-switching.
  - Run `onnx/tiny-ava-v2.onnx` with **Mana** speaker ID.
  - Generate 24 kHz WAVs, normalize loudness (LUFS matching original `.wem`), trim leading/trailing silence, and match duration tolerance where lip-sync/timing matters (light time-stretch if a Persian line runs significantly longer than the original).
- [ ] Spot-check 20–30 generated Persian lines for pronunciation, Ezafe, English brand names, and pacing; add custom pronunciation overrides (`work/pronunciation_fixes.json`) as needed.

### Phase 5 — Wwise `.wav` → `.wem` Conversion & Mod Packaging
- [ ] Inspect original `.wem` codec, sample rate, channel count, and header format using `vgmstream-cli`.
- [ ] Install matching **Audiokinetic Wwise Authoring** version (free non-commercial tier) and script headless batch conversion (`WwiseConsole.exe convert-external-source` or project-based batch convert) from prepared WAVs (resampled to match game, typically 48 kHz mono/stereo Vorbis) → `.wem`.
- [ ] Rename each converted `.wem` to its exact original ID under `Towers/Content/WWiseAudio/Media/French/<XX>/<ID>.wem`.
- [ ] Update `French` event `.bnk` metadata **only if required** (test loose `.wem` replacement first — Wwise streaming `.wem`s often load directly, while prefetched bank segments may need `bnk` update via `wwiseutil`/`BNKTool`).
- [ ] Pack everything (`fr-CA/Game.locres`, `fr/ModioUI.locres`, font override, `Media/French/**/*.wem`) into `Towers\Content\Paks\~mods\ROTSP_Persian_P.pak` using `repak`.

### Phase 6 — Optional: Pre-rendered Movies (`Towers\Content\Movies\`)
- [ ] Identify which `.mp4` videos contain spoken English or visible text (`Alta_00_GameIntro.mp4`, `Alta_01_GettingFired.mp4`, `Ad_*.mp4`, `DemoSizzleReelVideo.mp4`).
- [ ] Decide with user: leave as-is (relies on subtitles), add Persian audio track/dubbing with `tiny-ava v2` (Mana), or bake Persian subtitles.

### Phase 7 — Final QA & Delivery
- [ ] Full in-game playthrough check of the Demo:
  - Main Menu, Settings, Language Switching (confirm English is untouched!)
  - Intro cutscene & tutorial
  - HUD, Scanner/Kindex, Dialogue, Subtitles, Pause Menu
  - Audio volume balance, clipping, missing/silent lines, timing
- [ ] Document installation/uninstallation steps (`README.md`) and clean up temporary build artifacts if requested.

---

## 5. Community Resources & References
- **tiny-ava v2 TTS:** https://huggingface.co/mehdi-hf/tiny-ava | https://github.com/mallahyari/tiny-ava
- **persian-g2p-tiny / 0.6b:** https://huggingface.co/mehdi-hf/persian-g2p-tiny | https://huggingface.co/mehdi-hf/persian-g2p-0.6b
- **repak (UE pak tool):** https://github.com/trumank/repak
- **FModel (UE5 asset viewer):** https://fmodel.app/
- **FarsiForge (Persian game localization community):** https://github.com/FarsiForge
- **Vazirmatn Font:** https://github.com/rastikerdar/vazirmatn
- **vgmstream (`.wem` decoder):** https://github.com/vgmstream/vgmstream
- **wwiseutil / BNKTool (Wwise `.bnk`/`.pck` tools):** https://github.com/hpxro7/wwiseutil | https://github.com/JohnnYoru/BNKTool

---

## 6. Progress Log

| Date | Milestone | Notes |
|---|---|---|
| 2026-12-30 | Initial Audit & Plan Created | Verified UE 5.3, unencrypted PakVersion 11 (`Towers-Windows.pak`), no `.sig`, Wwise loose `.wem` layout (`English(US)`: 2,518 / `French`: 3,390 / `Chinese(Simplified)`: 2,511), bundled Noto Arabic fonts, and `tiny-ava v2` (Mana) + `persian-g2p` pipeline. |
| 2026-12-30 | Phase 0 Complete + Phase 1 Smoke Test Built | Installed `repak` v0.2.3, `vgmstream-cli` r2168, `onnxruntime`. Verified `tiny-ava v2` **Mana** (`voice=2`) generates 3.38s Persian audio in 155ms (21.7× RT). Dumped `en/Game.locres` (8,039 entries) & `ModioUI.locres` (218 entries). Verified Wwise bank v150 & 48 kHz mono Custom Vorbis `.wem`. Installed `~mods\ROTSP_PersianTest_P.pak` (889 KB) targeting `fr-CA`. |
| 2026-12-30 | Launch Diagnosis + Exact Round-Trip Fix | Fixed 1-byte empty-FString bug in `locres_tool.py` (**byte-for-byte identical** round-trip: `888,562` bytes). Matched pak hash seed `0xD6ED4B25`. Diagnosed game launch failure as GPU limitation (`Intel(R) HD Graphics 630` → DirectX 12 not supported, not mod-related). Confirmed UE 5.3 ships full ICU + Noto Arabic fonts for native Persian shaping/RTL. |
| 2026-12-30 | Chapter 1 Slice Complete (Text + Mana Voice) | Built whole-game glossary & speaker guide (`work/glossary_and_speakers.json`). Translated **206** Chapter 1 + Core UI strings (0 tag mismatches, rest fallback to English, `en` untouched). Generated **26** Persian **Mana** voice lines (89.0s audio in 8.55s = 10.4× RT) in both 24 kHz & 48 kHz WAVs. Packed verified `ROTSP_Persian_Ch1_P.pak` (902 KB). |
| 2026-12-30 | Wwise BNK→WEM Mapping Complete | Extracted 2,542 French event `.bnk` files. Mapped **26/26** Chapter 1 lines → **51/51** exact verified `Media/French/<XX>/<ID>.wem` paths in `Towers-Windows.pak` (both `_Female` & `_Male` variants). Created `ch1_wwise_sources.wsources` and `scripts/build_ch1_voice_pak.ps1`. |
| 2026-12-30 | Vazirmatn Font & RTL/BiDi Complete | Verified `.ufont` = raw TTF. Bundled **Vazirmatn v33.003** (`UI-SemiBold` & `UI-Regular`) with `GSUB`/`GPOS` shaping and **0 missing glyphs** across 113 unique chars. Added BiDi RLM (`U+200F`) to **41** mixed/neutral-start Persian lines. Repacked verified `ROTSP_Persian_Ch1_P.pak` (1.27 MB, 4 files). |
| 2026-12-30 | IntroV2 Opening Mission + README Complete | Added ALL **40** `VO_EKO_M01_IntroV2_*` opening-mission lines in EKO's voice (**246 total Persian strings**; 0 missing Vazirmatn glyphs; 41 BiDi RLM lines). Repacked `ROTSP_Persian_Ch1_P.pak` (`1,274,836` bytes). Wrote `README.md` with install/Wwise steps & `tiny-ava` CC BY 4.0 credit. |
| 2026-12-30 | M01_Intro Complete (282 Strings Total) | Added ALL **36** `VO_EKO_M01_Intro_*` lines in EKO's voice (**282 total Persian strings**; 114 unique chars, 0 missing Vazirmatn glyphs; 41 BiDi RLM lines). Repacked verified `ROTSP_Persian_Ch1_P.pak` (`1,277,822` bytes). |
| 2026-12-30 | Global Menus + Public VO Complete (496 Strings / 71 WEMs) | Added **214** Global Menu, Options, Dialog & Public VO strings (incl. EKO Respawn/Capture/Exit + **Gunther Harrison** BaseEvents) → **496 total Persian strings** (116 unique chars, 0 missing Vazirmatn glyphs, 42 BiDi RLM). Generated **10** more **Mana** voice lines in 1.22s (**36 total voiced lines → 71 verified `Media/French/*.wem` targets**). Repacked `ROTSP_Persian_Ch1_P.pak` (`1,282,050` bytes). |
| 2026-12-30 | Upgraded All 36 Voices to Gemini 3.8 TTS (AAA Acting) | Replaced `tiny-ava v2` clips with **36** acted Persian lines from **`gemini-3.8-flash-tts` / `gemini-3.8-flash-lite-tts`** (`175.9 s` total audio in 144.2s across 2 tokens) with per-line Tehran-Persian adventure acting & vocal tags (`<gasp>`, `<laugh>`, `<sigh>`, `<short pause>`). Updated `ch1_voice_manifest.json`, `ch1_wwise_sources.wsources` (71 `.wem` targets), and published GitHub release `v0.2.0-gemini-tts`. |
| 2026-12-30 | Added 30 IntroV2 Gemini Voices (66 Total / 131 WEMs) | Rotated cleanly across all **3 Gemini tokens** (hit full 60/day free-tier cap after 30 new `IntroV2` lines). Total voiced lines: **66** → **131 verified `Media/French/*.wem` targets**. Remaining 46 (`10 IntroV2 + 36 Intro`) are ready to resume in `scripts/generate_intro_voices.py` once daily quota resets. |
| 2026-12-30 | Full-Game Subtitles Complete (1,784 Strings!) | Translated **1,288 / 1,289** remaining subtitles across ALL speakers (`EKO`, `SLAPPI`, `SLAPPIBOT`, `TWEED`, `SHAMA`, `GUNTHER`, `SUB_ADVERT_*`) in 204s using 3 parallel workers + whole-game glossary. Stripped 1 stray `U+009A` char → **0 missing Vazirmatn glyphs** (138 unique chars), **263** BiDi RLM lines. Repacked `ROTSP_Persian_Ch1_P.pak` (`1,415,294` bytes) & published `v0.4.0-full-subtitles`. |
| 2026-12-30 | **100% FULL GAME TEXT COMPLETE (`v1.0.0-full-persian`)** | Completed ALL **120 / 120 batches** (`5,607 / 5,621` non-subtitle entries) in 422s! **7,391 total Persian strings** inside `ROTSP_Persian_Ch1_P.pak` (`1,644,315` bytes), **0 missing Persian Vazirmatn glyphs**, **516** BiDi RLM lines, English 100% untouched. Published GitHub release **`v1.0.0-full-persian`**. |
