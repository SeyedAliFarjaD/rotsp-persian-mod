# Revenge of the Savage Planet Demo — Persian (Farsi) Mod 🇮🇷

**نسخه فارسی در ادامه قرار دارد (Persian README below).**

A non-destructive **100% full-game Persian text** + **acted Gemini 3.8 TTS voice** mod for **Revenge of the Savage Planet Demo** (Unreal Engine 5.3, internal project `Towers`).

- **English is 100% untouched.** This mod replaces the **`fr-CA` / `French`** language slot.
- **Unmapped strings cleanly fall back to English.**
- **Font:** Bundled **Vazirmatn v33.003** (`Vazirmatn-UI-SemiBold` & `Vazirmatn-UI-Regular`) with verified `GSUB`/`GPOS` shaping, **0 missing Persian glyphs**, and **516 BiDi RLM (`U+200F`)** fixes.
- **Voice:** Powered by **Gemini 3.8 Flash TTS / Flash-Lite TTS** (`Kore` for **EKO**, `Aoede` for **Eva Pedantica**) with per-line Tehran-Persian adventure acting & vocal tags (`<gasp>`, `<laugh>`, `<sigh>`, `<short pause>`). *(Legacy `tiny-ava v2` pipeline kept as offline fallback.)*

## Install / Uninstall
1. Download **`ROTSP_Persian_Full_Mod.zip`** (~10 MB) from the [latest release (`v2.0.0-full-with-voice`)](https://github.com/SeyedAliFarjaD/rotsp-persian-mod/releases/tag/v2.0.0-full-with-voice).
2. Extract it directly into your game's `Windows\` folder so it places:
   `Towers\Content\Paks\~mods\ROTSP_Persian_Ch1_P.pak`
3. Launch the game on a **DirectX 12**-capable GPU → **Options → Language → French** (`فارسی (Persian)`). *(No scripts, no Wwise install, no extra tools needed!)*
4. **Uninstall:** Delete `ROTSP_Persian_Ch1_P.pak` from `Towers\Content\Paks\~mods\`. Zero original game files are modified.

## What Is Included

| Component | Count / Status | Location |
|---|---|---|
| **Full Game Text (`Game.locres`)** | **7,391 Persian strings** — **1,416/1,417** subtitles + **5,607/5,621** UI, Menus, Options, Kindex, Quests, Upgrades, Build Mode, Creatures, Loots & Achievements (*only credits/`PLACEHOLDER`/`DoNotTranslate`/numbers kept intact*) | `ROTSP_Persian_Ch1_P.pak` |
| Whole-Game Glossary & Speaker Guide | `EKO`, `EVA_PEDANTICA`, `SLAPPI`, `TWEED`, `SHAMA`, `GUNTHER`, `SYSTEM_UI` | `data/glossary_and_speakers.json` |
| Vazirmatn v33.003 Fonts | 3 fallback slots (`NotoKufiArabic-SemiBold`, `NotoNastaliqUrdu-SemiBold`, `NotoNaskhArabicUI-Regular`) | `ROTSP_Persian_Ch1_P.pak` |
| Persian Voice Audio (`Gemini 3.8 TTS`, acted) | **66** lines (Chapter 1 + Public/Global + 30 `IntroV2`) with adventure acting in 24 kHz WAV | `voice_ch1_24k/` |
| Wwise v150 `.wem` Mapping | **66/66** lines → **131** exact verified `Media/French/<XX>/<ID>.wem` paths | `data/ch1_wwise_wem_map.json` |

## Packing the Persian Voice Audio into Wwise `.wem`
Because the game uses **Wwise v150 (2023.1.x)** Custom Vorbis `.wem` files:
1. Install **Audiokinetic Wwise Authoring 2023.1.x** (free non-commercial tier).
2. Create a blank Wwise project (`.wproj`) containing the `Vorbis Quality High` Conversion ShareSet.
3. Run:
   ```powershell
   & "scripts\build_ch1_voice_pak.ps1" -WwiseProject "C:\path\to\BlankProject.wproj"
   ```

---

<div dir="rtl">

# مود فارسی‌ساز بازی Revenge of the Savage Planet Demo 🇮🇷

یک مود **کاملاً ایمن و قابل‌حذف** برای فارسی‌سازی **۱۰۰٪ متن کل بازی** به همراه **۶۶ خط وویس بازیگری‌شده با Gemini 3.8 TTS** برای نسخه‌ی دمو بازی **Revenge of the Savage Planet** (موتور Unreal Engine 5.3، نام داخلی پروژه `Towers`).

- **زبان انگلیسی ۱۰۰٪ دست‌نخورده باقی می‌ماند.** این مود فقط جایگزین اسلات **`fr-CA` / `French`** می‌شود.
- **فونت:** **Vazirmatn v33.003** (`UI-SemiBold` و `UI-Regular`) با پشتیبانی کامل `GSUB`/`GPOS`، **۰ گلیف فارسی گم‌شده** و **۵۱۶ خط اصلاح‌شده‌ی RTL / BiDi (`U+200F`)**.
- **صداگذاری:** ساخته‌شده با **Gemini 3.8 Flash TTS / Flash-Lite TTS** با کارگردانی بازیگری تهرانی، حس ماجراجویی و واکنش‌های صوتی (`<gasp>`، `<laugh>`، `<sigh>`، `<short pause>`). *(اسکریپت آفلاین `tiny-ava v2` هم به‌عنوان پشتیبان نگه داشته شده است.)*

## راهنمای نصب و حذف
1. فایل **`ROTSP_Persian_Full_Mod.zip`** (~۱۰ مگابایت) را از [آخرین ریلیز (`v2.0.0-full-with-voice`)](https://github.com/SeyedAliFarjaD/rotsp-persian-mod/releases/tag/v2.0.0-full-with-voice) دانلود کنید.
2. محتوای فایل زیپ را مستقیم داخل پوشه‌ی `Windows\` بازی اکسترکت کنید تا فایل زیر در مسیر درست قرار بگیرد:
   `Towers\Content\Paks\~mods\ROTSP_Persian_Ch1_P.pak`
3. بازی را روی یک کارت گرافیک **دارای پشتیبانی DirectX 12** اجرا کنید و از مسیر **Options → Language → French** (`فارسی (Persian)`) زبان فارسی را فعال کنید. *(بدون نیاز به هیچ اسکریپت یا برنامه‌ی اضافی!)*
4. **برای حذف:** فقط فایل `ROTSP_Persian_Ch1_P.pak` را از پوشه‌ی `Towers\Content\Paks\~mods\` پاک کنید. هیچ فایل اصلی بازی تغییر داده نمی‌شود.

## محتوای مود

| بخش | تعداد / وضعیت | مسیر |
|---|---|---|
| **متن کامل بازی (`Game.locres`)** | **۷,۳۹۱ رشته‌ی فارسی** — **۱,۴۱۶/۱,۴۱۷** زیرنویس + **۵,۶۰۷/۵,۶۲۱** منوها، تنظیمات، کایندکس، مأموریت‌ها، ارتقاها، حالت ساخت‌وساز، موجودات، آیتم‌ها و اچیومنت‌ها *(فقط تیتراژ، `PLACEHOLDER`، `DoNotTranslate` و اعداد دست‌نخورده مانده‌اند)* | `ROTSP_Persian_Ch1_P.pak` |
| فرهنگ لغات و راهنمای لحن گوینده‌ها | `EKO`، `EVA_PEDANTICA`، `SLAPPI`، `TWEED`، `SHAMA`، `GUNTHER`، `SYSTEM_UI` | `data/glossary_and_speakers.json` |
| فونت Vazirmatn v33.003 | ۳ اسلات فونت پشتیبان (`NotoKufiArabic-SemiBold`، `NotoNastaliqUrdu-SemiBold`، `NotoNaskhArabicUI-Regular`) | `ROTSP_Persian_Ch1_P.pak` |
| وویس‌های فارسی (`Gemini 3.8 TTS`) | **۶۶ خط بازیگری‌شده** (فصل اول + عمومی/جهانی + ۳۰ خط `IntroV2`) با کیفیت 24 kHz | `voice_ch1_24k/` |
| نگاشت `.wem` برای Wwise v150 | **۶۶/۶۶ خط** ← **۱۳۱ مسیر دقیق تأییدشده** در `Media/French/<XX>/<ID>.wem` | `data/ch1_wwise_wem_map.json` |

## تبدیل و تزریق صداهای فارسی به Wwise (اختیاری)
چون بازی از فایل‌های صوتی **Wwise v150 (2023.1.x)** با فرمت Custom Vorbis (`.wem`) استفاده می‌کند:
1. نرم‌افزار **Audiokinetic Wwise Authoring 2023.1.x** (نسخه رایگان غیرتجاری) را نصب کنید.
2. یک پروژه‌ی خالی (`.wproj`) دارای `Vorbis Quality High` بسازید.
3. دستور زیر را اجرا کنید:
   ```powershell
   & "scripts\build_ch1_voice_pak.ps1" -WwiseProject "C:\path\to\BlankProject.wproj"
   ```

</div>

---

## Credits & Licenses
- **TTS (primary):** Google Gemini 3.8 Flash TTS / Flash-Lite TTS
- **TTS (offline fallback):** Powered by `tiny-ava` (Mehdi Allahyari / OncillaAI) — https://huggingface.co/mehdi-hf/tiny-ava (CC BY 4.0)
- **Font:** Vazirmatn by Saber Rastikerdar — https://github.com/rastikerdar/vazirmatn (OFL 1.1)
- **Tools:** `repak` (https://github.com/trumank/repak), `vgmstream` (https://github.com/vgmstream/vgmstream), `fontTools`.
