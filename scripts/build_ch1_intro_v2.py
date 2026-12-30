#!/usr/bin/env python3
"""
Expands Chapter 1 Persian localization with ALL 40 VO_EKO_M01_IntroV2_* opening mission lines
in EKO's signature witty, warm, slightly snarky conversational Persian (using whole-game glossary).
Re-applies BiDi RLM (U+200F) and repacks ROTSP_Persian_Ch1_P.pak with Vazirmatn fonts.
"""
import json
import os
import subprocess
import sys

BASE = r"C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod"
IN_JSON = os.path.join(BASE, "work", "fr_ca_ch1.json")

INTRO_V2_FA = {
    "VO_EKO_M01_IntroV2_DoubleJumpBlocker_ApproachFirstCreatures_01":
        "اوه چه بامزه‌ست! اسکنش کن! از چی ساخته شده؟ گوشت؟ قارچ؟ سیلیکون؟",
    "VO_EKO_M01_IntroV2_DoubleJumpBlocker_BrowserPrinterMenu_01":
        "ببینیم اون تو چی برای چاپ کردن داریم.",
    "VO_EKO_M01_IntroV2_DoubleJumpBlocker_EnoughCarbon_01":
        "خب دیگه کافیه! برگرد پیش چاپگر و دست به کار شو.",
    "VO_EKO_M01_IntroV2_DoubleJumpBlocker_ExitMenuAfterCraftingDoubleJump_01":
        "حالا دیگه باید بتونیم از اون صخره‌ها رد بشیم و دنبال زیستگاهمون بگردیم.",
    "VO_EKO_M01_IntroV2_DoubleJumpBlocker_IntroScanEverything_01":
        "یادت باشه، یک مهاجر باسواد یعنی یک مهاجر موفق! یکی از بخش‌های اصلی مأموریتمون ثبت این اکوسیستم بیگانه توی پایگاه داده کایندکسه. پس اسکنرت را روشن کن و یه موجود، یه گیاه عجیب، یا هر چیز جالبی را اسکن کن!",
    "VO_EKO_M01_IntroV2_DoubleJumpBlocker_InvestigateWreackage_01":
        "خب این اطراف نویدبخش به نظر می‌رسه. بریم یکم آشغال اسکن کنیم!",
    "VO_EKO_M01_IntroV2_DoubleJumpBlocker_MenuHoverUpgrade1_01":
        "آره، خودشه! رانشگرهای پرش همون چیزیه که لازم داریم.",
    "VO_EKO_M01_IntroV2_DoubleJumpBlocker_MenuHoverUpgrade1_BeforeBlocker_01":
        "رانشگرهای پرش، عالیه! چی از یک پرش بهتره؟ دو تا پرش! حقیقت همینه.",
    "VO_EKO_M01_IntroV2_DoubleJumpBlocker_MenuHoverUpgrade2_HaveResources_01":
        "ببینم! همین الان هم همه‌ی مواد لازم را داری! عجب آدم منظم و آماده‌ای هستی. بزن اون دکمه‌ی چاپ را!",
    "VO_EKO_M01_IntroV2_DoubleJumpBlocker_MenuHoverUpgrade2_NeedResources_01":
        "اوه، ولی برای چاپ این یکی باید یکم منابع پایه جمع کنیم... که البته کاری نداره. بریم یکم سر به سر حیات وحش اطراف بذاریم.",
    "VO_EKO_M01_IntroV2_DoubleJumpBlocker_PassedBlocker_01":
        "آخ، جنگل! چه باصفا! اونم این‌قدر نزدیک ساحل. حالا اون زیستگاه کجاست...",
    "VO_EKO_M01_IntroV2_DoubleJumpBlocker_ReachBlocker1_01":
        "اوه بالاخره یه مانع کوچولو! یه صخره‌ی ریز! حیف که حتی همین هم فعلاً برای بدن ضعیف و گوشتیت زیادی سخته.",
    "VO_EKO_M01_IntroV2_DoubleJumpBlocker_ReachBlocker2_AfterScanPrinter_01":
        "فکر کنم اون چاپگر سه‌بعدی که توی ساحل پیدا کردی بذاره تجهیزاتت را ارتقا بدم... برو یه نگاهی بنداز. منوها را بگرد و یه نقشه بریز.",
    "VO_EKO_M01_IntroV2_DoubleJumpBlocker_ReachBlocker2_AfterSeenUpgrade_01":
        "خب، یادته توی منوی چاپگر سه‌بعدی ساحل اون رانشگرهای پرش را دیدی؟ لازمشون داریم. برو بسازشون.",
    "VO_EKO_M01_IntroV2_DoubleJumpBlocker_ReachBlocker2_BeforeScanPrinter_01":
        "شاید بهتر باشه توی لاشه اون عقب دنبال یه چیز به دردبخور بگردیم، مثل نردبون یا یه همچین چیزی. برو همه‌شو اسکن کن.",
    "VO_EKO_M01_IntroV2_DoubleJumpBlocker_ReachBlocker_UpgradeCrafted_01":
        "بهت ایمان دارم! بپر! بپر!",
    "VO_EKO_M01_IntroV2_DoubleJumpBlocker_ScannedFirstCreature_01":
        "راستی، من همه‌ی این اطلاعات را دارم به پایگاه داده کایندکس اضافه می‌کنم. هر وقت خواستی کشفیاتت را ببین.",
    "VO_EKO_M01_IntroV2_DoubleJumpBlocker_ScannedFirstPlantAndCreature_01":
        "یادت نره هر چی سر راهت دیدی اسکن کنی. مطمئنم جلوتر حسابی به کارمون میاد. نپرس از کجا می‌دونم!",
    "VO_EKO_M01_IntroV2_DoubleJumpBlocker_ScannedFirstPlant_01":
        "فوق‌العاده! این اولین گیاه بیگانه‌ی ماست که تحلیل، نمونه‌برداری و توی کایندکس ثبت شد. یادت باشه، دانش یعنی قدرت!",
    "VO_EKO_M01_IntroV2_GunBlocker_ApproachBlocker_AfterScanAndWeapon_01":
        "باز هم کریستال؛ ولی این بار راهمون را بسته. هیچ‌چیز نیست که یه تیر پلاسما حلش نکنه!",
    "VO_EKO_M01_IntroV2_GunBlocker_ApproachBlocker_AfterScan_01":
        "باز هم کریستال؛ ولی این بار راهمون را بسته. یه راهی برای نابود کردنشون لازم داری.",
    "VO_EKO_M01_IntroV2_GunBlocker_ApproachBlocker_BeforeScan_01":
        "کریستال! راهمون را بسته. هر وقت شک داشتی، اسکنش کن!",
    "VO_EKO_M01_IntroV2_GunBlocker_ApproachHealthPlant_01":
        "اوه، اون گیاهِ نسبتاً آشنا را با میوه‌ی نارنجی اون‌طرف می‌بینی؟ سنسورهام می‌گن خاصیت درمانی داره! برو بزن بهش!",
    "VO_EKO_M01_IntroV2_GunBlocker_BypassedBlockerWithoutGun_01":
        "دارم می‌بینم چی کار می‌کنی! بدون تفنگ، آره؟ فکر نکنم جواب بده، ولی خب اختیار با خودته! اگه انجامش بدی حتماً می‌ره توی یوتیوب.",
    "VO_EKO_M01_IntroV2_GunBlocker_ExitMenuAfterCraftingWeapon_01":
        "بالاخره! الان دیگه باید بتونی راهت را به جلو باز کنی.",
    "VO_EKO_M01_IntroV2_GunBlocker_NeedToCraftWeapon1_01":
        "هر چقدر هم بدم بیاد اعتراف کنم، به نظر می‌رسه وقتش رسیده یه سلاح بسازی... آخرش همیشه می‌رسیم همین‌جا.",
    "VO_EKO_M01_IntroV2_GunBlocker_NeedToCraftWeapon2_HaveResources_01":
        "و از شانس خوبت، همین الان هم از اون رگه‌های معدنی آلومینیوم کافی جمع کردی! پس معطل نکن و یک سلاح خوشگل، غیرقابل‌ردیابی و فقط برای دفاع شخصی چاپ کن!",
    "VO_EKO_M01_IntroV2_GunBlocker_NeedToCraftWeapon2_NeedResources_01":
        "ولی اول به یکم آلومینیوم نیاز داری. دارم چند تا رگه‌ی معدنی خوب این نزدیکی‌ها تشخیص می‌دم. محیط را بگرد!",
    "VO_EKO_M01_IntroV2_GunBlocker_PassedBlocker_01":
        "پیشرفت! حالا چی... خب، دارم گونه‌های جدیدی توی منطقه‌ی بعدی تشخیص می‌دم که بعضی‌هاشون قلمروطلب‌ترن. یادت باشه توی دستورالعمل‌های آلتا هیچ‌چیز جلوی شکارت را نمی‌گیره؛ یا فرار ازشون. یا حتی خوردنشون!",
    "VO_EKO_M01_IntroV2_GunBlocker_ReachBlockerAfterCraftingWeapon_01":
        "وقت بنگ بنگ و تیراندازیه!",
    "VO_EKO_M01_IntroV2_GunBlocker_ResourcesCollected_Done_01":
        "خب کافیه! برگردیم پیش چاپگر تا دستگاه مشکل‌گشا و پرتابگرِ پرتابه‌مون را بسازیم.",
    "VO_EKO_M01_IntroV2_GunBlocker_ResourcesCollected_Half_01":
        "آلومینیوم بیشتر! فوق‌العاده‌ست.",
    "VO_EKO_M01_IntroV2_GunBlocker_SurveyPingBack_01":
        "خب، تجهیزات استاندارد کاوشگریت یه ابزار بررسی برد کوتاه داره که یه جورایی مثل سونار کار می‌کنه. نه تنها می‌گه چقدر چیز خوب اطرافته، بلکه اگه خوب گوش بدی یه صدای پینگ از سمت نزدیک‌ترین گنج‌ها می‌شنوی. الان امتحانش کن!",
    "VO_EKO_M01_IntroV2_JumpGap_CombatEnded_01":
        "خلاص شدیم! پشه‌ان؟ مگس‌ان؟ از همه‌شون متنفرم.",
    "VO_EKO_M01_IntroV2_JumpGap_CombatStarted_01":
        "نذار اون مگس‌ها برات قلدری کنن! از خودت دفاع کن!",
    "VO_EKO_M01_IntroV2_JumpGap_CrossedJumpGap1_01":
        "خب، الان دیگه باید بهت بگم که حسابی توی دردسر افتادیم.",
    "VO_EKO_M01_IntroV2_JumpGap_CrossedJumpGap2_01":
        "طبق فهرست پرتاب، قرار بود بعد از بیدار شدن از خواب کرایو، صحیح و سالم توی زیستگاه باشیم. ولی خب مشخصه که نیستیم. با توجه به لاشه‌ای که قبلاً دیدیم، سفینه‌مون موقع ورود به جو متلاشی شده؛ و بدتر از اون، همه‌ی تجهیزاتت گم شده. باید تمرکزمون را بذاریم روی پیدا کردنشون... یا جایگزین کردنشون.",
    "VO_EKO_M01_IntroV2_JumpGap_CrossedJumpGap3_01":
        "ولی اون کارِ نسخه‌ی آینده‌ی توئه. توِ امروز هنوز باید زیستگاه را پیدا کنی.",
    "VO_EKO_M01_IntroV2_JumpGap_ReachedJumpGap_01":
        "بپر!",
    "VO_EKO_M01_IntroV2_JumpGap_ReachingDeadEnd_01":
        "بن‌بست! شاید وقت خوبی باشه یکم ارتفاع بگیریم و اوضاع را از بالا بررسی کنیم.",
}

with open(IN_JSON, encoding="utf-8") as f:
    doc = json.load(f)

added = 0
for ns in doc["namespaces"]:
    if ns["namespace"] == "DTB_VoiceOver_ScriptLines_Subtitles":
        for k in ns["keys"]:
            if k["key"] in INTRO_V2_FA:
                k["value"] = INTRO_V2_FA[k["key"]]
                added += 1

print(f"Applied {added}/{len(INTRO_V2_FA)} VO_EKO_M01_IntroV2 Persian translations!")
with open(IN_JSON, "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, indent=2)

# Re-run Vazirmatn + RTL/BiDi verification + repack
subprocess.check_call([sys.executable, os.path.join(BASE, "scripts", "apply_vazir_and_rtl.py")])
