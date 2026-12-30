#!/usr/bin/env python3
"""
Adds ALL 36 VO_EKO_M01_Intro_* Chapter 1 lines in EKO's exact witty, warm conversational Persian
using the whole-game glossary (کایندرد، زیستگاه، آلتا، اکو، کرایو، ماده لزج نارنجی).
Re-runs Vazirmatn glyph verification + BiDi RLM polish + repacks ROTSP_Persian_Ch1_P.pak.
"""
import json
import os
import subprocess
import sys

BASE = r"C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod"
IN_JSON = os.path.join(BASE, "work", "fr_ca_ch1.json")

INTRO_FA = {
    "VO_EKO_M01_Intro_ActivateHabitat_Activation_01":
        "تبریک! زیستگاه براق و جدیدت با برند کایندرد فعال شده و آماده‌ی استفاده است! حواست باشد با وجود تمام تلاش ما برای حفظ کیفیت بالا، مقداری فرسودگی و خط‌وخش طبیعی است.",
    "VO_EKO_M01_Intro_ActivateHabitat_AfterActivation_01":
        "فوق‌العاده‌ست! برو تو. یادت نره پاهات را پاک کنی!",
    "VO_EKO_M01_Intro_ActivateHabitat_AlmostAtHabitatReveal_01":
        "دیگه باید خیلی نزدیک شده باشیم... توی استخون‌های رباتیم حسش می‌کنم!",
    "VO_EKO_M01_Intro_ActivateHabitat_HabitatReveal_01":
        "آها، اونجاست! بیا بریم پایین تا بالاخره یه دقیقه راحت بشینیم و نفسی تازه کنیم... بعدش هم بریم سر کار.",
    "VO_EKO_M01_Intro_ActivateHabitat_NearBlockedOpenWorld_01":
        "متأسفم، ولی بیمه‌ی شرکت شرط گذاشته قبل از این‌که جلوتر بری باید همه‌ی ۵۳ دوره‌ی آموزشی شروع به کار را بگذرانی! وقتی توی زیستگاهت جا افتادی فقط... سه چهار هفته طول می‌کشه!",
    "VO_EKO_M01_Intro_ActivateHabitat_NearHabitat_01":
        "خب، ماژول زیستگاه در کل سالم به نظر می‌رسه، ولی تقریباً یک قرنه که این‌جا مونده. سعی کن روشنش کنی!",
    "VO_EKO_M01_Intro_Crater_Exit_01":
        "این‌جا را ببین! چه منظره‌ای! خب البته به جز همه‌ی این لاشه‌های در حال سوختن. یه جای عالی برای یک ماجراجویی پرهیجان دیگه! چی قراره کشف کنیم؟ امیدوارم زیستگاهمون را. دارم یه سیگنال ضعیف از اون‌طرف صخره‌ها می‌گیرم. به پیش، کاوشگر شجاع!",
    "VO_EKO_M01_Intro_Crater_TryGettingOut_01":
        "خب دیگه، بریم؟ اگه نتونی از این دهانه بیای بیرون، این قراره یه ماجراجویی خیلی کوتاه باشه!",
    "VO_EKO_M01_Intro_HungryTree_EnterArea_01":
        "به نظر می‌رسه مسیر جلو دوباره بسته شده! باید یه بار دیگه روی قدرت مشاهده‌ی تیزت حساب کنیم، بهترین دوست جدیدم!",
    "VO_EKO_M01_Intro_HungryTree_FirstBeetleAfterScan_01":
        "خوشش اومد! بیشتر پیدا کن!",
    "VO_EKO_M01_Intro_HungryTree_FirstBeetleBeforeScan_01":
        "هاها، درخت‌های گوشت‌خوار! عاشقشونم. به نظر می‌رسه غذا دادن بهش باعث شد ریشه‌هایی که راه را بسته بودن عقب بکشه... باز هم بهش غذا بده!",
    "VO_EKO_M01_Intro_HungryTree_LastBeetle_01":
        "خب، به نظر می‌رسه مسیر باز شده. برو جلو! زیستگاه دیگه نباید خیلی دور باشه!",
    "VO_EKO_M01_Intro_HungryTree_PickUpBeetle_BeforeScanTree_01":
        "اوه، این کوچولو را ببین! چه بامزه‌ست! چه آبداره!",
    "VO_EKO_M01_Intro_HungryTree_ScanTree_01":
        "اوه، یه کوچولوی گرسنه! چی می‌تونیم بهش بدیم بخوره؟",
    "VO_EKO_M01_Intro_InsideHabitat_AfterHRVideo_01":
        "خب، این یکم ناامیدکننده و یه ذره هم نگران‌کننده‌ست. من... فکر کنم دیگه خودمونیم و خودمون؟",
    "VO_EKO_M01_Intro_InsideHabitat_EkoVoiceSelection_01":
        "صدای من را پیدا کردی! یادت باشه من یک دستیار هوش مصنوعیم، پس می‌تونم شبیه هر کسی که بخوای حرف بزنم! می‌تونم دوست خارجی مغرورت باشم یا همراه شوخ‌طبعت که با تیکه‌های بامزه روزت را بسازه. هر وقت هم خواستی می‌تونی عوضم کنی. چقدر دلنشین!",
    "VO_EKO_M01_Intro_InsideHabitat_EkoVoiceSelection_Confirmed_01":
        "انتخاب خوبیه!",
    "VO_EKO_M01_Intro_InsideHabitat_EkoVoiceSelection_Sample1_01":
        "می‌تونم این‌جوری حرف بزنم!",
    "VO_EKO_M01_Intro_InsideHabitat_EkoVoiceSelection_Sample2_01":
        "این‌جوری هم می‌تونم حرف بزنم!",
    "VO_EKO_M01_Intro_InsideHabitat_EkoVoiceSelection_Sample3_01":
        "یا اون‌جوری.",
    "VO_EKO_M01_Intro_InsideHabitat_EkoVoiceSelection_Sample4_01":
        "یا دوباره این‌جوری.",
    "VO_EKO_M01_Intro_InsideHabitat_EkoVoiceSelection_Sample5_01":
        "من گروت هستم.",
    "VO_EKO_M01_Intro_InsideHabitat_FaceSelection_01":
        "حالا کافی است عکس پروفایل شرکتیت را انتخاب کنی تا وارد بشی.",
    "VO_EKO_M01_Intro_InsideHabitat_FirstTimeInside1_01":
        "خونه‌ی گرم و نرم! بهترین زیستگاهِ ارزون‌قیمتی که یک کارفرمای صرفه‌جو می‌تونست پیدا کنه!",
    "VO_EKO_M01_Intro_InsideHabitat_FirstTimeInside2_01":
        "حرف کارفرما شد، مثل این‌که قبل از رسیدنت یک پیام خوشامدگویی گرم فرستادن! چقدر بافکر. می‌تونی روی نمایشگر اصلی ببینیش.",
    "VO_EKO_M01_Intro_InsideHabitat_OnboardingSurveyDone2_01":
        "فوق‌العاده! راه افتادیم! الان دیش مخابراتی بیرونی را باز می‌کنم تا به... یه لحظه صبر کن. یه مشکلی پیش اومده. دیش باز شده ولی هیچی کار نمی‌کنه. فکر کنم باید بری یه نگاهی بهش بندازی.",
    "VO_EKO_M01_Intro_InsideHabitat_OnboardingSurveyDone_01":
        "ممنون! همه‌چیز مرتبه. آماده‌ی حرکتیم!",
    "VO_EKO_M01_Intro_InsideHabitat_ScanEverything_01":
        "ولی کار کاره! حالا اگه لطف کنی روی ترمینال کامپیوتر هویتت را تأیید کنی، یک تنظیم اولیه‌ی یک‌بارمصرف هست که باید انجام بدیم.",
    "VO_EKO_M01_Intro_InsideHabitat_SeverancePackage_01":
        "اول از همه این. به نظر می‌رسه باید این را دیجیتال امضا کنی، وگرنه مأموریت من برای کمک بهت همین‌جا تموم می‌شه.",
    "VO_EKO_M01_Intro_NearFirstOrangeGoo_01":
        "اوه، دارم یک موجود زنده‌ی خوراکی خیلی قوی همین نزدیکی‌ها تشخیص می‌دم. برای پیشرفت علم برو پیداش کن! فقط اول اسکنش کن، محض احتیاط.",
    "VO_EKO_M01_Intro_NewGameStart_01":
        "سلام! اسم من اکو است و توی این ماجراجویی همراه تو خواهم بود. مثل یک دوست وفادار هوات را دارم و هر وقت خطر یا فرصتی پیش بیاد خبرت می‌کنم!",
    "VO_EKO_M01_Intro_NewGameStart_EKOBootUp_01":
        "درسته که اون فرود به نرمیِ چیزی که دوست داشتیم نبود، ولی مثل هر اتفاق بزرگ دیگه می‌تونه زاویه‌ی دیدت را عوض کنه!",
    "VO_EKO_M01_Intro_OrangeGoo_FirstLevelUp_01":
        "خلاصه که الان باید حس کنی قوی‌تر، سریع‌تر و سرحال‌تری. باحاله! اگه یکی دیگه از اینا دیدی، بخورش!",
    "VO_EKO_M01_Intro_OrangeGoo_Near3rdOrangeGoo_01":
        "یه دونه دیگه از این میوه‌مانندهای نارنجی! واقعاً همه‌جا هستن؛ و همه‌شون عین هم. انگار عمداً اون‌جا گذاشته شدن تا آدم‌های وسواسی که کار بهتری ندارن جمعشون کنن!",
    "VO_EKO_M01_Intro_OrangeGoo_Near4thOrangeGoo_01":
        "خب دیگه روش‌های گفتنش تموم شد. فقط اون ماده لزج نارنجی را بخور دیگه، باشه؟!... لطفاً؟",
    "VO_EKO_M01_Intro_OrangeGoo_NearSecondOrangeGoo_01":
        "اوه، یکی دیگه از اون توده‌های نارنجی! مثل پاستیل‌های بیگانه! کی می‌دونه عوارض بلندمدت خوردنشون چیه... ولی ارتقاهای کوتاه‌مدتشون معرکه‌ست!",
}

with open(IN_JSON, encoding="utf-8") as f:
    doc = json.load(f)

added = 0
for ns in doc["namespaces"]:
    if ns["namespace"] == "DTB_VoiceOver_ScriptLines_Subtitles":
        for k in ns["keys"]:
            if k["key"] in INTRO_FA:
                k["value"] = INTRO_FA[k["key"]]
                added += 1

print(f"Applied {added}/{len(INTRO_FA)} VO_EKO_M01_Intro Persian translations!")
with open(IN_JSON, "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, indent=2)

# Re-run Vazirmatn + RTL/BiDi verification + repack
subprocess.check_call([sys.executable, os.path.join(BASE, "scripts", "apply_vazir_and_rtl.py")])
