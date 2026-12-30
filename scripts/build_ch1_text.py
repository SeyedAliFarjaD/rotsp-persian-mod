#!/usr/bin/env python3
"""
Builds the Chapter 1 Vertical Slice Persian localization JSON (fr-CA slot, English untouched).
Every translation follows work/glossary_and_speakers.json:
  - EKO: upbeat, witty, slightly snarky conversational Persian (uses «تو»).
  - Eva Pedantica (Alta VP): polite, chilling corporate PR formal Persian (uses «شما»).
  - System/UI: crisp, clean modern gaming Persian.
All untouched keys fall back cleanly to the original English text.
"""
import json
import os
import re
import sys

BASE = r"C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod"
EN_JSON = os.path.join(BASE, "work", "en_game_locres.json")
OUT_JSON = os.path.join(BASE, "work", "fr_ca_ch1.json")

with open(EN_JSON, encoding="utf-8") as f:
    doc = json.load(f)

TRANSLATIONS = {
    # ---------------------------------------------------------
    # CORE MENUS & OPTIONS (System / UI Register)
    # ---------------------------------------------------------
    "GlobalMenusStringTable": {
        "Play": "شروع بازی",
        "Start": "شروع",
        "Continue_Caps": "ادامه",
        "Options": "تنظیمات",
        "OptionsText": "تنظیمات",
        "OptionsButton": "تنظیمات",
        "Quit": "خروج",
        "Back": "بازگشت",
        "BackText": "بازگشت",
        "PressAnyKey": "یک کلید را فشار دهید",
        "ResumeButton": "ادامه",
        "Full_Parentheses": "(پر)",
        "OGMMinusOneLife": "۱- جان",
        "NoDataAvailable": "<<< داده‌ای موجود نیست >>>",
        "NoData": "<<<داده‌ای نیست>>>",
        "Undiscovered_Caps_Enclosed": "<<<کشف‌نشده>>>",
        "Ads": "ویدیو",
    },
    "UI/OptionsMenu": {
        "Audio": "صدا",
        "Video": "تصویر",
        "Subtitles": "زیرنویس",
        "LANGUAGE": "زبان",
        "Language_Capitalized": "زبان",
        "French": "فارسی (Persian)",
        "English": "English",
        "Apply_Capitalized": "اعمال",
        "ApplySettings_Capitalized": "اعمال تنظیمات",
        "AdjustBrightness_Caps": "تنظیم روشنایی",
        "Aim_Caps": "نشانه",
    },
    "DialogButtons": {
        "Continue": "ادامه",
    },
    "UI/DialogButtons": {
        "Continue": "ادامه",
    },
    "SessionAndProfile": {
        "AButtonContinue": "ادامه",
    },

    # ---------------------------------------------------------
    # OFFICIAL DEMO STRING TABLE (58 keys — UI / Demo Register)
    # ---------------------------------------------------------
    "OfficialDemoStringTable": {
        "DemoAbilityScreen_SpoilerAlert": "***خطر لو رفتن داستان***",
        "ButtonText_PlayAbilitiesDemo": "آزمایشگاه توانایی‌ها",
        "DemoAbilityFirstScreen_Title": "آزمایشگاه توانایی‌ها",
        "InfoStation_BoostedTetherJump_Title": "پرش تقویتی با قلاب کشش",
        "InfoStation_BounceCreature_Title": "موجودات پرشی",
        "InfoStation_BounceCreature_Text": "توده‌های ژلاتینی فنری هر چیزی را که بهشان بخورد به هوا پرتاب می‌کنند!\r\n\r\n<action id=\"ToolSelectionSlotA\"/> یا <action id=\"ToolSelectionSlotB\"/> را نگه دارید و یک توده ژلاتینی بردارید.\r\n\r\n<action id=\"FireWeapon\"/> را برای نشانه‌گیری نگه دارید و رها کنید تا پرتاب شود. یک موجود را به هوا بپرید!",
        "BuyFullGameStorePage": "نسخه کامل بازی را بخرید! به صفحه فروشگاه سر بزنید!",
        "InfoStation_ChargedJump_Title": "پرش شارژی",
        "InfoStation_ChargedShot_Title": "شلیک شارژی سطح ۱ و ۲",
        "InfoStation_WaterGun_Text": "با شلنگ فشار قوی اسپریتزر همه چیز را تمیز کنید! برای سیراب کردن بعضی گیاهان هم عالی است.\r\n\r\n<action id=\"ToolSelectionSlotA\"/> یا <action id=\"ToolSelectionSlotB\"/> را نگه دارید تا شلنگ فشار قوی را انتخاب کنید و <action id=\"FireWeapon\"/> را برای پاشیدن آب نگه دارید!\r\n\r\nبهتر از آن، خودکار با جذب رطوبت هوا پر می‌شود.",
        "NearEndOfDemo_Title": "نزدیک به پایان...",
        "Demo": "نسخه آزمایشی",
        "ButtonText_PlayIntro": "شروع بازی",
        "ButtonText_PlayTutorial": "شروع بازی",
        "InfoStation_Survey_Text": "<action id=\"SurveyArea\"/> را بزنید تا اطراف را بررسی کنید.\r\n\r\nبررسی محیط هدف فعلی و منابع حیاتی نزدیک شما را نمایان می‌کند. خوب ببینید و گوش کنید!\r\n\r\nهر وقت گم شدید، <action id=\"SurveyArea\"/> را بزنید و سمت نشانگر طلایی بروید.",
        "InfoStation_Menu_Title": "راهنمای منوها",
        "InfoStation_ScanEcholocate_Text": "اسکن کردن اطلاعات کاملی از محیط به شما می‌دهد؛ به‌خصوص برای پیدا کردن نقاط ضعف موجودات.\r\n\r\n<action id=\"ScannerMode\"/> را بزنید تا حالت اسکن روشن شود و هر چه می‌بینید اسکن کنید.\r\n\r\nهمه چیزهایی که اسکن می‌کنید در کایندکس ثبت می‌شوند.",
        "InfoStation_WhipLassoCapture_Text_3": "به نقطه ضعف شلیک کنید تا موجود گیج شود.\r\n\r\nهر زمان می‌توانید با <action id=\"SurveyArea\"/> نقطه ضعف را آشکار کنید.",
        "DemoAbilityFirstScreen_FirstDesc": "هشدار لو رفتن داستان! این بخش برای امتحان کردن ارتقاهای مراحل پایانی است؛ اگر می‌خواهید غافلگیری نسخه کامل برایتان بماند، همین الان برگردید!",
        "InfoStation_Slurries_Title": "معجون‌ها و ساخت‌وساز",
        "InfoStation_Slurries_Text": "معجون‌ها جزء اصلی ساخت ارتقاهای اختیاری هستند.\r\n\r\nهر بار که یکی پیدا کنید، می‌توانید در چاپگر سه‌بعدیِ زیستگاه خودتان توانایی‌های قوی‌تری بسازید.\r\n\r\nمی‌توانید با یک تله‌پورتر به زیستگاه برگردید یا به کاوش ادامه دهید!",
        "InfoStation_WhipLassoCapture_Text_2": "بعضی موجودات را قبل از گرفتن باید گیج کنید.\r\n\r\nبا <action id=\"ScannerMode\"/> موجود را اسکن کنید تا نقطه ضعفش را پیدا کنید.",
        "Spoilers": "اسپویل!",
        "DemoIntroSplash_Title": "ممنون که بازی کردید",
        "InfoStation_WhipLassoCapture_Text_1": "از شلاق می‌توانید برای پرت کردن موجودات یا گرفتن آن‌ها استفاده کنید.\r\n\r\nبرای ضربه با شلاق <action id=\"Whip\"/> را بزنید.\r\n\r\n<action id=\"Whip\"/> را نگه دارید تا کمند بیرون بیاید، نشانه بگیرید و رها کنید تا موجود را بگیرید.",
        "Infostation_Welcome_Text": "این ایستگاه‌های اطلاعات در نسخه کامل بازی وجود ندارند.\r\n\r\nاینجا گذاشتیمشان تا نکاتی را که معمولاً با بازی کردن، ارتقا و گشتن یاد می‌گیرید سریع‌تر ببینید.\r\n\r\nهنگام خواندن این متن، تایمر نسخه آزمایشی متوقف می‌شود؛ چون خیلی مهربانیم! (البته در حالت دونفره هنوز راهی پیدا نکردیم زمان را طوری نگه داریم که یکی از دو نفر اذیت نشود.)",
        "InfoStation_BouncePadHeigth_Text": "این توده‌های ژلاتینی فنری هر چیزی را به هوا پرتاب می‌کنند! چند بار رویشان بپرید تا ارتفاع بگیرید.\r\n\r\nبعضی در محیط هستند، ولی می‌توانید خودتان هم بردارید و پرتابشان کنید.",
        "InfoStation_Glide_Title": "خودتان را به زمین پرت کنید... و نرسید!",
        "InfoStation_Survey_Title": "با بررسی محیط راهتان را پیدا کنید",
        "DemoIntroSplash_Desc": "این فایل ذخیره را نگه می‌داریم تا اگر نسخه کامل را خریدید از همین‌جا ادامه دهید. آزمایشگاه توانایی‌ها هم هست اگر می‌خواهید قدرت‌های بعدی را امتحان کنید!",
        "DemoOutroSplash_Desc_NoAbilities": "این فایل ذخیره را برای نسخه کامل نگه می‌داریم. در نسخه آزمایشی نمی‌توانید ادامه‌اش دهید، اما همیشه می‌توانید یک بازی جدید شروع کنید.",
        "DemoAbilityFirstScreen_SecondDesc": "شما را بدون هدف مشخصی رها کرده‌ایم. بازی اصلی سه خط داستانی دارد، اما در این آزمایشگاه فقط برای گشت‌وگذار آمده‌اید.",
        "InfoStation_WeaponWheel_Text": "تعدادی سلاح و ابزار از قبل برایتان باز شده است. بعضی موجودات به روشی غیر از تفنگ نیاز دارند.\r\n\r\n<action id=\"ToolSelectionSlotA\"/> یا <action id=\"ToolSelectionSlotB\"/> را نگه دارید تا چرخ سلاح باز شود.\r\n\r\nرها کنید تا ابزار انتخاب‌شده در آن خانه قرار بگیرد.",
        "InfoStation_WeaponWheel_Title": "چرخ سلاح",
        "InfoStation_Welcome_Title": "به ایستگاه‌های اطلاعات خوش آمدید",
        "InfoStation_ScanEcholocate_Title": "می‌خواهید بیشتر بدانید؟",
        "DemoAbilityFirstScreen_ThirdDesc": "زمان محدودی برای گشتن در استلاریس پرایم دارید و پیشرفتتان ذخیره نمی‌شود. در فضا ناهار مجانی نمی‌دهند!",
        "InfoStation_SlappiTeleporter_Text": "برای این‌که بفهمید این وسیله چه کار می‌کند باید نسخه کامل بازی را تجربه کنید!",
        "NearEndOfDemo_Text": "تقریباً به پایان نسخه آزمایشی رسیده‌اید. بعد از ساخت شلنگ فشار قوی تمام می‌شود.\r\n\r\nاگر می‌خواهید بیشتر بگردید، الان وقتش است؛ وگرنه باید بازی جدید شروع کنید.",
        "InfoStation_ChargedShot_Text": "تفنگ شما می‌تواند شارژ شود و شلیک‌های ویرانگری بزند.\r\n\r\n<action id=\"FireWeapon\"/> را نگه دارید، صبر کنید شارژ شود، رها کنید و آشوب را تماشا کنید.\r\n\r\nدر سطح اول یک انفجار تکی می‌زند؛ در سطح دوم تیرها بین هدف‌ها کمانه می‌کنند و جهنم به پا می‌کنند!",
    },

    # ---------------------------------------------------------
    # CHAPTER 1: Q100_FindYourHabitat (7 keys)
    # ---------------------------------------------------------
    "Quest/Q100_FindYourHabitat": {
        "GetTextHealingTuto.K2Node_FormatText_6.Format": "\r\n\r\nاختیاری:\r\n{check} از گیاه حیاتی برای درمان خود استفاده کن",
        "Make Text Scan Stuff.K2Node_FormatText_0.Format": "\r\n\r\nاختیاری:\r\n{done_plant} یک گیاه را اسکن کن\r\n{done_creature} یک موجود را اسکن کن",
        "Make Text Scan Stuff_2.K2Node_FormatText_0.Format": "\r\n\r\nاختیاری:\r\n{done_plant} یک گیاه را اسکن کن\r\n{done_creature} یک موجود را اسکن کن",
        "Make Text Scan Stuff_2_2.K2Node_FormatText_0.Format": "\r\n\r\nاختیاری:\r\n{done_plant} یک گیاه را اسکن کن\r\n{done_creature} یک موجود را اسکن کن",
        "Make Text Feed Tree.K2Node_FormatText_0.Format": "\r\n\r\n{first_done} چیزی پیدا کن که دوست دارد بخورد{count}",
        "Make Text Feed Tree.K2Node_FormatText_2.Format": "\r\n{foodDelivered} به اندازه‌ی کافی غذا برایش بیاور: {curent}/{total}",
        "BuildTextEnterHabitat.K2Node_Select_0.Option 1": " هر دوتاتون!",
    },

    # ---------------------------------------------------------
    # CHAPTER 1: Q100_StringTable Tutorials (32 keys)
    # ---------------------------------------------------------
    "Quest/Q100_StringTable": {
        "Tuto_HealthPlant_Title": " آموزش: گیاه حیاتی",
        "Tuto_HealthPlant_Text": "به این گیاه ضربه بزنید یا با آن تعامل کنید تا میوه‌های درمانی‌اش را آزاد کند.",
        "Tuto_PickUpAndThrow_Text": "<action id=\"FireWeapon\"/> را برای نشانه‌گیری نگه دارید و برای پرتاب رها کنید\r\n<action id=\"DropHeldItem\"/> را برای انداختن بزنید",
        "Tuto_SprintJump_Text": "پریدن هنگام دویدن شما را دورتر می‌برد\r\n\r\nهنگام حرکت <action id=\"Sprint\"/> را بزنید تا بدوید\r\n<action id=\"Jump\"/> را دوبار بزنید تا دوپرش کنید",
        "Tuto_Shooting_AfterCraft_Text": "<action id=\"FireWeapon\"/> را بزنید تا شلیک کنید\r\n<action id=\"AimingDownSights\"/> را نگه دارید تا دقیق‌تر نشانه بگیرید",
        "Tuto_Shooting_AtBlocker_Text": "<action id=\"FireWeapon\"/> را بزنید تا شلیک کنید\r\n<action id=\"AimingDownSights\"/> را نگه دارید تا دقیق‌تر نشانه بگیرید",
        "Tuto_Shooting_Combat_Text": "<action id=\"FireWeapon\"/> را بزنید تا شلیک کنید\r\n<action id=\"AimingDownSights\"/> را نگه دارید تا دقیق‌تر نشانه بگیرید",
        "Tuto_DoubleJump_AfterCraft_Text": "در هوا دوباره <action id=\"Jump\"/> را بزنید تا دوپرش کنید",
        "Tuto_DoubleJump_AtBlocker_Text": "در هوا دوباره <action id=\"Jump\"/> را بزنید تا دوپرش کنید",
        "Tuto_ScanningMode_Printer_Text": "<action id=\"ScannerMode\"/> را بزنید تا حالت اسکن روشن یا خاموش شود",
        "Tuto_ScanningMode_ScanEverything_Text": "<action id=\"ScannerMode\"/> را بزنید تا حالت اسکن روشن یا خاموش شود",
        "Tuto_Sprint_Text": "هنگام حرکت <action id=\"Sprint\"/> را بزنید تا بدوید\r\n\r\nدویدن انرژی شما را مصرف می‌کند",
        "Tuto_Slide_Text": "هنگام حرکت <action id=\"Sprint\"/> را بزنید تا بدوید.\r\nدوباره <action id=\"Slide\"/> را بزنید تا سُر بخورید.",
        "Tuto_Survey2_Text": "<action id=\"SurveyArea\"/> را بزنید تا اطراف را بررسی کنید و هدف فعلی مشخص شود",
        "Tuto_Survey_Text": "<action id=\"SurveyArea\"/> را بزنید تا اطراف را بررسی کنید و چیزهای جالب را ببینید. خوب گوش دهید!",
        "Tuto_QuestObjective_Text": "<action id=\"SurveyArea\"/> را بزنید تا هدف فعلی و نشانگر مقصد نمایش داده شود",
        "Tuto_Melee_Text": "<action id=\"Whip\"/> را بزنید تا به موجودات نزدیک ضربه بزنید",
        "Tuto_DoubleJump_AtBlocker_Title": "یادآوری: رانشگرهای پرش",
        "Tuto_Shooting_AtBlocker_Title": "یادآوری: تیراندازی",
        "Tuto_Shooting_Combat_Title": "یادآوری: تیراندازی",
        "Tuto_Survey2_Title": "یادآوری: بررسی محیط",
        "Tuto_PickUpAndThrow_Title": "آموزش: حمل اشیا",
        "Tuto_DoubleJump_AfterCraft_Title": "آموزش: رانشگرهای پرش",
        "Tuto_Melee_Title": "آموزش: نبرد نزدیک",
        "Tuto_QuestObjective_Title": "آموزش: هدف مأموریت",
        "Tuto_ScanningMode_Printer_Title": "آموزش: حالت اسکن",
        "Tuto_ScanningMode_ScanEverything_Title": "آموزش: حالت اسکن",
        "Tuto_Shooting_AfterCraft_Title": "آموزش: تیراندازی",
        "Tuto_Slide_Title": "آموزش: سر خوردن",
        "Tuto_SprintJump_Title": "آموزش: پرش در حال دویدن",
        "Tuto_Sprint_Title": "آموزش: دویدن",
        "Tuto_Survey_Title": "آموزش: بررسی محیط",
    },

    # ---------------------------------------------------------
    # CHAPTER 1: QUEST_100_Substates (69 keys — EKO's Voice!)
    # ---------------------------------------------------------
    "Quest/QUEST_100_Substates": {
        "ActivateHabitatGameUIDescription": "زیستگاه را فعال کن! باید یک دکمه‌ی بزرگ درست جلویش باشد.",
        "ActivateHabitatQuestLogUISubtitle": "زیستگاهت را فعال کن!",
        "ReachDeadEndQuestLogUIDetails": "عالیه! بالاخره. بریم سمت زیستگاه.\r\n\r\nمطمئنم دیگه باید همین نزدیکی‌ها باشه.\r\n\r\nچشمت هم به بقیه‌ی چیزهای جالب باشه. این سیاره پر از شگفتیه!",
        "WatchIntroVideoQuestLogUIDetails": "آلتا برامون یه پیام خوشامدگویی گذاشته که حتماً خیلی دلنشین و دوست‌داشتنیه!\r\n\r\nدیگه صبرم تموم شده تا این اقامتگاه تازه را برای ورود قریب‌الوقوع بقیه‌ی مهاجرها آماده کنم!",
        "WatchIntroVideoGameUIDescription": "آلتا یک پیام خوشامدگویی گذاشته! روی نمایشگر اصلی تماشایش کن.",
        "ReachGunBlockerQuestLogUIDetails": "خب، برگشتیم سر برنامه‌ی همیشگیمون.\r\n\r\nزیستگاهت را پیدا کن! بعد می‌تونیم مأموریتمون را جدی شروع کنیم.",
        "CompleteIntroSurveyGameUIDescription": "هویتت را روی کامپیوتر تأیید کن. صدای من را انتخاب کن! چهره‌ی خودت را انتخاب کن!",
        "BrowseToDoubleJumpUpgradeQuestLogUISubtitle": "چاپگر سه‌بعدی را بگرد",
        "BrowseToDoubleJumpUpgradeGameUIDescription": "در چاپگر سه‌بعدی دنبال یک وسیله‌ی به دردبخور بگرد.{scan_stuff}",
        "ScanPrinterQuestLogUISubtitle": "لاشه را بررسی کن",
        "ScanPrinterGameUIDescription": "لاشه را برای پیدا کردن هر چیز مفیدی بگرد...{scan_stuff}",
        "GetResourcesForWeaponQuestLogUISubtitle": "منابع لازم برای ساخت تفنگ را جمع کن",
        "UnlockWeaponQuestLogUISubtitle": "یک تفنگ بساز!",
        "UnlockDoubleJumpQuestLogUISubtitle": "«رانشگرهای پرش زوت» را بساز",
        "UnlockWeaponGameUIDescription": "تپانچه‌ی «آرام‌بخش» گریف و اسپلانکر را بساز.\r\n\r\nنکته: منابع را برگردان پیش چاپگر تا ازشان استفاده کنی{healing}",
        "UnlockDoubleJumpGameUIDescription": "ارتقای رانشگرهای پرش زوت را با چاپگر سه‌بعدی بساز.\r\n\r\nنکته: منابع را برگردان پیش چاپگر تا ازشان استفاده کنی.{scan_stuff}",
        "EnterHabitatQuestLogUISubtitle": "وارد زیستگاه شو",
        "EnterHabitatGameUIDescription": "وارد خانه‌ی جدیدت شو!{coop}",
        "ExitCraterQuestLogUISubtitle": "از دهانه بیا بیرون! کار سختی نیست.",
        "FeedTreeQuestLogUISubtitle": "به درخت... غذا بده؟",
        "FeedTreeGameUIDescription": "به درخت... غذا بده؟{subpoints}",
        "JumpAcrossGapQuestLogUISubtitle": "یه راهی برای رد شدن پیدا کن!",
        "GetResourcesForWeaponGameUIDescription": "منابع کافی برای ساخت یک سلاح پیدا و جمع‌آوری کن...\r\n\r\nمنابع مورد نیاز:{resources}{healing}",
        "ReachDoubleJumpBlockerQuestLogUISubtitle": "زیستگاه را پیدا کن! امیدوارم نزدیک باشه.",
        "ReachDoubleJumpBlockerGameUIDescription": "زیستگاه را پیدا کن!{scan_stuff}",
        "ReachGunBlockerGameUIDescription": "زیستگاه را پیدا کن...{healing}",
        "FindHabitatAfterTreeQuestLogUISubtitle": "زیستگاهت را پیدا کن!",
        "FindHabitatAfterWeaponQuestLogUISubtitle": "زیستگاهت را پیدا کن!",
        "ReachDeadEndQuestLogUISubtitle": "زیستگاهت را پیدا کن!",
        "ReachGunBlockerQuestLogUISubtitle": "زیستگاهت را پیدا کن!",
        "ReachDeadEndGameUIDescription": "زیستگاهت را پیدا کن.",
        "GetResourcesForDoubleJumpQuestLogUISubtitle": "کربن کافی جمع کن",
        "GetResourcesForDoubleJumpGameUIDescription": "از حیات وحش محلی کربن کافی جمع کن تا رانشگرهای پرش زوت را بسازی!\r\n\r\nمنابع مورد نیاز:{resources}{scan_stuff}",
        "ExitHabitatQuestLogUISubtitle": "برو بیرون",
        "ExitHabitatQuestLogUIDetails": "برو بیرون. یه هوایی بخور. الان آماده‌ای بقیه‌ی تجهیزات باشکوهت را پیدا کنی.\r\n\r\nیا اصلا فقط بچرخ و از مناظر لذت ببر!",
        "JumpAcrossGapQuestLogUIDetails": "هاها، یه شکاف کوچولو!\r\n\r\nاگه جرأتش را داری بپر.",
        "EnterHabitatQuestLogUIDetails": "خونه‌ی گرم و نرم!\r\n\r\nبرو تو، استراحت کن و نفسی تازه کن.",
        "ScanTreeGameUIDescription": "محیط را بررسی کن و راهی برای کنار زدن ریشه‌هایی که مسیر را بسته‌اند پیدا کن.\r\n\r\nنکته: از اسکنرت استفاده کن!",
        "ExitCraterQuestLogUIDetails": "فرود خوبی نبود، ولی حداقل زنده‌ایم!\r\n\r\nبرای شروع با هدف‌های کوچیک و شدنی، لطفاً از این دهانه بیا بیرون.",
        "UnlockDoubleJumpQuestLogUIDetails": "وقت ساخت‌وسازه!\r\n\r\nنذاریم اون بریناردهای بیچاره الکی تلف بشن. کربنت را بردار و دکمه‌ی چاپ را روی اون چاپگر سه‌بعدی توی ساحل بزن.",
        "FeedTreeQuestLogUIDetails": "گرسنه‌شه! یا حداقل حاضره غذا بخوره.\r\n\r\nبهش غذا بده ببینیم چی می‌شه. فقط چی دوست داره؟",
        "GetResourcesForWeaponQuestLogUIDetails": "وقت تیراندازیه!\r\n\r\nاگه منابع درست را پیدا کنی، می‌تونیم یه تفنگ بسازیم و به سمت زیستگاه ادامه بدیم.\r\n\r\nحتماً یه چیزی این اطراف هست که به کارمون بیاد. سنگ؟ کریستال؟ قارچ؟",
        "PassDoubleJumpBlockerQuestLogUISubtitle": "برو عمیق‌تر توی جنگل...",
        "PassDoubleJumpBlockerQuestLogUIDetails": "از روی صخره بپر!\r\n\r\nتو می‌تونی!\r\n\r\nبپر! بپر به سوی آزادی! (و زیستگاهت.)",
        "CompleteIntroSurveyQuestLogUISubtitle": "وارد کامپیوتر شو",
        "ScanTreeQuestLogUISubtitle": "راهی از بین ریشه‌های درخت پیدا کن",
        "FindHabitatAfterWeaponQuestLogUIDetails": "آفرین! عجب پرشی!\r\n\r\nالان یکم کمتر می‌ترسی، ولی هنوز به همون اندازه گمی.\r\n\r\nپس زیستگاهت را پیدا کن. قبل از این‌که از گرسنگی بمیری.",
        "PassGunBlockerQuestLogUIDetails": "آفرین! الان دیگه مسلحی! هورا!\r\n\r\nبه نظرم کریستال‌ها نباید برای از بین رفتن به تفنگ نیاز داشته باشن، ولی خب فعلاً اوضاع همینه.\r\n\r\nبرگرد توی جنگل و بزن بترکون!",
        "ActivateHabitatQuestLogUIDetails": "بله! موفقیت!\r\n\r\nاینجاست. حالا چطوری روشنش کنیم؟ باید یه کلیدی جایی باشه...",
        "ScanGunBlockerQuestLogUISubtitle": "کریستال‌های عجیب را اسکن کن",
        "ScanGunBlockerGameUIDescription": "کریستال‌های عجیب را اسکن کن!{healing}",
        "PassGunBlockerQuestLogUISubtitle": "به کریستال‌ها شلیک کن!",
        "PassGunBlockerGameUIDescription": "با شلیک راهت را از بین کریستال‌ها باز کن...{healing}",
        "ScanGunBlockerQuestLogUIDetails": "کریستال‌های عجیبی‌ان! براق، یکم ناجور و به‌طرز عجیبی خوشگل.\r\n\r\nبا این حال دوست دارم راهی برای از بین بردنشون پیدا کنم: پس اسکنش کن.",
        "ReachDoubleJumpBlockerQuestLogUIDetails": "قرار بوده زیستگاهت همراه همه‌ی تجهیزاتت زودتر فرستاده بشه و یه جایی روی این سیاره باشه.\r\n\r\nمتأسفانه با این‌که می‌دونم کجاست، نمی‌تونم بگم چطوری بهش برسی. سمت نشانگر روی قطب‌نمات برو!",
        "BrowseToDoubleJumpUpgradeQuestLogUIDetails": "چاپگر سه‌بعدی پر از تجهیزاته — البته برای بعضی‌هاش باید چالش‌هایی را کامل کنی که بعداً بهش می‌رسیم — فعلاً دنبال یه چیزی بگرد که کمکت کنه از این مانع کوچولو بپری...",
        "GetResourcesForDoubleJumpQuestLogUIDetails": "چند راه برای پیدا کردن منابع تازه هست: بعضیا توی کریستال‌ها قفل شدن، ولی خیلی بیشترش توی حیات وحش محلیه.\r\n\r\nمی‌دونم یکم بی‌رحمانه‌ست، ولی ضرر اونا سود ماست! چندتاشون را بزن تا کربن کافی برای ساخت رانشگرهای پرش گیرمون بیاد.",
        "JumpAcrossGapGameUIDescription": "حتماً یه راهی برای رد شدن هست...",
        "ScanTreeQuestLogUIDetails": "این ریشه‌ها راه را بستن و اون درخت خیلی عجیبه. شاید از اون عجیب‌های به‌دردبخور!\r\n\r\nاسکنش کن تا یکم کار علمی بکنیم.",
        "WatchIntroVideoQuestLogUISubtitle": "پیام جدیدت را ببین!",
        "UnlockWeaponQuestLogUIDetails": "همه‌مون دوست داریم وانمود کنیم هیچ‌وقت به تفنگ نیاز پیدا نمی‌کنیم؛ برای کسایی که توی خونه‌ی امنشون روی مبل جلوی تلویزیون نشستن شاید واقعاً درست باشه.\r\n\r\nولی تو اینجایی، روی یک سیاره‌ی بیگانه، وسط یه عالمه موجود عجیب و خطرناک. پس برو اون تفنگ را بردار!",
        "ScanPrinterQuestLogUIDetails": "یه راهی می‌خوایم تا تجهیزات بسازیم!\r\n\r\nزیستگاهت یه چاپگر سه‌بعدی خوشگل و براق داره، ولی سفینه‌ت هم یکی داشت! ببینیم از سقوط جون سالم به در برده یا نه. لاشه را بگرد و اسکنش کن!",
        "PassDoubleJumpBlockerGameUIDescription": "حالا دیگه می‌تونی بپری... دوبار! بزن توی جنگل و به کاوش ادامه بده.{scan_stuff}",
        "ExitCraterGameUIDescription": "سقوط کردی. صحنه را ترک کن.",
        "ExitHabitatGameUIDescription": "آماده‌ی کاوش هستی! از زیستگاه خارج شو.",
        "CompleteIntroSurveyQuestLogUIDetails": "اخراج شدی.\r\n\r\nجزئیاتش روی کامپیوتر منتظرته.\r\n\r\nولی مهم‌تر از همه باید هویتمون را تأیید کنیم و تجهیزاتمون را راه بندازیم تا این‌جا تنها زنده بمونیم.",
        "FindHabitatAfterTreeQuestLogUIDetails": "زیستگاهت هنوز یه جایی اون بیرون توی جنگل رها شده.\r\n\r\nبرو پیداش کن. قبل از این‌که از گرسنگی بمیری.",
        "FindHabitatAfterTreeGameUIDescription": "زیستگاهت الان دیگه باید نزدیک باشه...",
        "FindHabitatAfterWeaponGameUIDescription": "زیستگاهت الان دیگه باید نزدیک باشه...",
    },

    # ---------------------------------------------------------
    # CHAPTER 1 VOICE-OVER & INTRO SUBTITLES (Speaker-Aware!)
    # ---------------------------------------------------------
    "DTB_VoiceOver_ScriptLines_Subtitles": {
        # Eva Pedantica — Alta Interglobal VP (Formal, chilling corporate PR)
        "SUB_ADVERT_Alta_00_GameIntro_01": (
            "<00:00.00>\n<00:03.24>سلام!\n<00:05.00>نام من ایوا پدانتیکا است،\n"
            "<00:06.27>معاون بخش تازه‌ای از بزرگ‌ترین شرکت جهان: آلتا اینترگلوبال،\n"
            "<00:12.12>و با افتخار به تازه‌ترین ابتکار ما خوش آمدید:\n"
            "<00:15.16>آلتا اینترستلار!\n"
            "<00:18.04>اگرچه شاید ما را تنها به عنوان بزرگ‌ترین و موفق‌ترین هلدینگ\n"
            "<00:21.09>در جهان شناخته‌شده بشناسید، به تازگی هدف تازه‌ای در پیش گرفته‌ایم:\n"
            "<00:26.08>استعمار فضا!\n"
            "<00:29.12>به همین دلیل کارفرمای قبلی شما، کایندرد ایروسپیس را خریداری کردیم\n"
            "<00:33.20>و اکنون شما میان ستارگان به سوی خانه‌ی جدیدتان در حرکتید.\n<00:39.00>\n"
            "<00:40.06>با فناوری ثبت‌شده‌ی آلتاپورت ما، تمام تجهیزات\n"
            "<00:44.15>مورد نیاز اقامتگاه جدیدتان را مستقیماً به سیاره‌ی مقصد منتقل کردیم.\n"
            "<00:48.09>و اگرچه خیلی دوست داشتیم همین کار را برای شما هم انجام دهیم،\n"
            "<00:50.26>فناوری فعلی ما فعلاً ماده‌ی زیستی را مایع می‌کند!\n"
            "<00:54.17>به جای آن، حدود یک قرن است که عمیق و آرام\n"
            "<00:58.28>در یکی از کپسول‌های کرایو آلتا خوابیده‌اید!\n"
            "<01:02.06>شاید زیاد به نظر برسد، اما برای شما در یک چشم‌به‌هم‌زدن گذشت!\n"
            "<01:05.29>چه بهای اندکی برای چنین ماجراجویی شگفت‌انگیزی!\n"
            "<01:09.29>شما نخستین ساکن این سیاره‌ی کشف‌نشده خواهید بود!\n"
            "<01:14.23>پس از فرود، کافی است زیستگاه خود را روشن کنید و تجهیزاتتان را بردارید.\n"
            "<01:19.09>سپس می‌توانید ساختمان‌های بیشتری سفارش دهید تا این مکان\n"
            "<01:23.00>به یک جامعه‌ی کوچک و کارآمد تبدیل شود.\n"
            "<01:25.24>پس از آن، آلتا به زودی ده‌ها\n"
            "<01:29.00>مهاجر تازه‌نفس را به سوی شما خواهد فرستاد.\n"
            "<01:31.14>مأموریت شما ساختن یک پایگاه پررونق با کمک این مهاجران\n"
            "<01:35.27>برای بشریت در اعماق فضاست.\n"
            "<01:39.14>همه‌ی ما در دفتر مرکزی بی‌نهایت هیجان‌زده‌ایم که شما را\n"
            "<01:44.07>در خانواده‌ی آلتا بپذیریم\n"
            "<01:45.16>و مشتاق حمایت از شما در ماجراجویی‌هایتان هستیم!\n"
            "<01:49.06>به پیش و رو به بالا!"
        ),
        "SUB_ADVERT_Alta_01_GettingFired_01": (
            "<00:00.00>\n<00:04.05>[آواز تبلیغاتی] آلتا رؤیاهایت را می‌سازد، آلتا با نیروی خانواده‌ها.\n"
            "<00:09.21>[گوینده] آلتا. با نیروی خانواده‌ها.\n<00:12.14>\n"
            "<00:21.23>خوش آمدید، همکار گرامی آلتا اینترگلوبال!\n"
            "<00:26.05>چقدر خوشحال بودیم که شرکت قبلی شما،\n"
            "<00:29.03>کایندرد ایروسپیس را خریداری کردیم،\n"
            "<00:30.15>و می‌خواهیم بدانید چقدر تعهد شما به\n"
            "<00:34.10>روش آلتا اینترگلوبال را ارج می‌نهیم!\n"
            "<00:36.29>با این حال، متأسفانه\n"
            "<00:38.27>مجبور شده‌ایم با شما خداحافظی کنیم.\n"
            "<00:40.01>اخراج شدید!\n<00:41.15>خب.\n"
            "<00:42.09>امیدواریم شما زنده باشید و با تمام\n"
            "<00:46.25>وسایل و تجهیزاتتان به سلامت رسیده باشید.\n"
            "<00:49.15>در ابتدا قصد داشتیم از شما بخواهیم همه را برایمان پس بفرستید،\n"
            "<00:52.28>اما با کمال مسرت اعلام می‌کنم هزینه‌ی ارسال بسیار سرسام‌آور بود،\n"
            "<00:56.20>پس می‌توانید آن‌ها را پیش خودتان نگه دارید!\n"
            "<00:58.20>البته تمام گارانتی‌ها باطل هستند.\n"
            "<01:00.27>پس گرچه رؤیای اولیه‌ی ما برای گسترش کلونی‌های جدید آلتا اینترگلوبال\n"
            "<01:04.10>در سراسر جهان فعلاً متوقف شده است،\n"
            "<01:07.03>مطمئنیم از همکاریتان با شرکت لذت بردید.\n"
            "<01:10.04>اطلاعات بیشتر از طریق ایمیل به کامپیوتر زیستگاهتان ارسال خواهد شد.\n"
            "<01:17.09>همان طور که یک مدیر قدیمی روزی به من گفت:\n"
            "<01:19.12>می‌توانید به شهر ترحم سر بزنید، اما نمی‌توانید آن‌جا زندگی کنید.\n"
            "<01:21.27>پس بهترین استفاده را ببرید!\n<01:24.00>\n"
            "<01:30.12>[آواز تبلیغاتی] آلتا رؤیاهایت را می‌سازد، آلتا با نیروی خانواده‌ها."
        ),
        # EKO — Chapter 1 (M01) Voice Lines (Upbeat, witty, snarky conversational Persian)
        "VO_EKO_M01_A3E1_FirstSlitherflySpawn_01": "اون... اون تکه سنگ الان یه حشره به دنیا آورد؟",
        "VO_EKO_M01_A3E1_NearChest_01": "اوه، یه جعبه تدارکات دیگه! برو یه نگاهی بنداز.",
        "VO_EKO_M01_A3E1_SlitherflyAmbushComplete_01": "ایول! حالا که خطر رفع شد، جعبه تدارکات باز شد!",
        "VO_EKO_M01_A3E1_SlitherflyAmbushStart_01": "کمینه! از این جعبه ارزشمند دفاع کن!",
        "VO_EKO_M01_A3E1_Wave1and2_Defeated_01": "وای خدای من! زنده موندی! دیگه معجزه‌ها هیچ‌وقت تموم نمی‌شن.",
        "VO_EKO_M01_A3E1_Wave2_Start_01": "اوه، لابد فصل تخم‌ریزیه! حس می‌کنی هوا چقدر مرطوبه؟",
        "VO_EKO_M01_A3E2_EnterZone_01": "اوه، یکی دیگه از اون درخت‌های گوشت‌خوار جلوتره!",
        "VO_EKO_M01_A3E2_OpenDoor_01": "و... خوابید! بزن بریم!",
        "VO_EKO_M01_A3E3_FirstSlimeSpawn_01": "اون... یه دسرِ چشم‌داره؟",
        "VO_EKO_M01_A3E3_SlimeSplit_01": "دیگه بهش شلیک نکن! فقط داری بدترش می‌کنی!",
        "VO_EKO_M01_A3E4_EnterTree_01": "حالا یه راهی برای بالا رفتن پیدا کنیم!",
        "VO_EKO_M01_A3E4_SeeShooterPlant_01": "اون چیه دیگه؟ اه! تف می‌کنه!",
        "VO_EKO_M01_A3E4_SeeTree_01": "عجب درختِ غول‌پیکریه!",
        "VO_EKO_M01_A3E5_HippoDefeated_01": "همون پایین بمون، موجود بدِ بد!... واقعاً باید روی جمله‌بندی‌هام کار کنم.",
        "VO_EKO_M01_A3E5_HippoReveal_01": "اونجاست! چقدر بزرگ و آبداره! یادت باشه قبل از گرفتن باید اول گیجش کنی!",
        "VO_EKO_M01_A3E5_ReachPlateau2_QuestStarted_01": "خب، موجودی که لازم داریم همین نزدیکی‌هاست... چشمت تیز باشه و شیشه‌ی کلاهت تمیز!",
        "VO_EKO_M01_A3E5_ReachPlateau_01": "عجب جای قشنگیه! چه منظره‌ای! یه مرداب کوچیک و آروم.",
        "VO_EKO_M01_A3E5_Wave1_01": "داره درخواست کمک می‌کنه!",
        "VO_EKO_M01_A3E5_Wave2_01": "اون بالا! چند تا اسلیترفلای!",
        "VO_EKO_M01_A3E9_BeetleReveal_01": "و می‌خوان ما را بکشن...",
        "VO_EKO_M01_A3E9_EnterCave_01": "مرطوب، تاریک و پر از چاله‌های اسید... خیلی دلنشینه!",
        "VO_EKO_M01_A3E9_FirstBeetle_01": "پوسته‌شو ببین... این دیگه چیه؟ چندشه! با شلاق بکنش!",
        "VO_EKO_M01_Explore_LandOnMushroomPlatformAboveSwamp_01": "۱۹ تا! ۱۹ تا سکوی قارچی! تو که داری می‌گردی، من می‌شمارم. عاشق شمردنم! ببین؟ ۱ گیاه، ۲ گیاه، ۳ گیاه...",
        "VO_EKO_Craft_SurveyIconTagger_01": "واقعاً که چه اسم باکلاسی!",
        "VO_EKO_Creature_AlphaPufferExploding_01": "سه... دو... یک... بوم!",
    },
}

TAG_RE = re.compile(r"\{[a-zA-Z0-9_]+\}|<action\s+id=\"[^\"]+\"/>")

applied = 0
tag_errors = []

for ns in doc["namespaces"]:
    ns_name = ns["namespace"]
    if ns_name not in TRANSLATIONS:
        continue
    tmap = TRANSLATIONS[ns_name]
    for k in ns["keys"]:
        key = k["key"]
        if key in tmap:
            src = k["value"]
            dst = tmap[key]
            src_tags = sorted(TAG_RE.findall(src))
            dst_tags = sorted(TAG_RE.findall(dst))
            if src_tags != dst_tags:
                tag_errors.append((ns_name, key, src_tags, dst_tags))
            k["value"] = dst
            applied += 1

print(f"Applied {applied} Chapter 1 + Core UI Persian translations (remaining keys cleanly fallback to English).")
if tag_errors:
    print("TAG MISMATCHES FOUND:")
    for e in tag_errors:
        print(" ", e)
    sys.exit(1)
else:
    print("Tag & placeholder QA check: 0 mismatches (100% PASS)!")

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, indent=2)
print("Saved:", OUT_JSON)
