#!/usr/bin/env python3
"""
Adds core Global Menus, Options, Dialog Buttons, and Public/Global VO lines
(respawn, generic capture, Habitat exit prompts, base events) in speaker-aware Persian.
Re-runs Vazirmatn glyph verification + BiDi RLM polish + repacks ROTSP_Persian_Ch1_P.pak.
"""
import json
import os
import re
import subprocess
import sys

BASE = r"C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod"
IN_JSON = os.path.join(BASE, "work", "fr_ca_ch1.json")

EXTRA_TRANSLATIONS = {
    "DialogButtons": {
        "Cancel": "انصراف",
        "Continue": "ادامه",
    },
    "UI/DialogButtons": {
        "Cancel": "انصراف",
        "Continue": "ادامه",
        "No": "خیر",
        "OKAY": "باشه",
        "Yes": "بله",
    },
    "UI/OptionsMenu": {
        "Accept": "پذیرفتن",
        "Accessibility": "دسترسی‌پذیری",
        "AimAssist": "کمک به نشانه",
        "AimDownSights": "نشانه‌گیری دقیق",
        "Aiming": "نشانه‌گیری",
        "Analyze": "تحلیل",
        "AntiAliasingOption": "ضد لبه‌تیرگی",
        "AntiAliasingQuality": "کیفیت ضد لبه‌تیرگی",
        "AssignTool": "تجهیز ابزار / (نگه داشتن) تخصیص",
        "Best": "بهترین",
        "Bindings": "تنظیم کلیدها",
        "Boost": "شتاب",
        "CAMPAIGN": "داستان",
        "COMBAT": "نبرد",
        "Camera": "دوربین",
        "CameraShake": "لرزش دوربین",
        "CameraShakeScale": "شدت لرزش دوربین",
        "Campaign_Capitalized": "داستان",
        "ChangeControllerLayout": "مشاهده چیدمان",
        "ChangeWirelessControllerLayout": "مشاهده چیدمان",
        "ChargedJump": "پرش شارژی",
        "ChattinessLevel": "تنظیم پرحرفی اکو روی «هیچ» روی درک داستان اثر می‌گذارد",
        "ClearBinding": "پاک کردن کلید",
        "ClickPrimaryOrSecondaryToChangeBinding": "برای تغییر کلید، روی کادر اول یا دوم کلیک کنید: ",
        "Combat_Capitalized": "نبرد",
        "Controls": "کنترل‌ها",
        "Crouch": "نشستن",
        "DISPLAY": "نمایش",
        "DLSSAuto": "خودکار",
        "DLSSBalanced": "متعادل",
        "DLSSPerformance": "کارایی",
        "DLSSQuality": "کیفیت",
        "DLSSSuperResolution": "وضوح فوق‌العاده",
        "DLSSUltraPerformance": "کارایی حداکثری",
        "Dash": "یورش",
        "DefaultValue2.2": "مقدار پیش‌فرض: ۲.۲",
        "DialogueVolume": "صدای دیالوگ‌ها",
        "Disabled": "غیرفعال",
        "Display_Capitalized": "نمایش",
        "Dive": "شیرجه",
        "Dodge": "جاخالی",
        "EKOChattinessLevel": "میزان پرحرفی اکو",
        "EKOVoice": "صدای اکو",
        "EffectsQuality": "کیفیت جلوه‌ها",
        "EquipWeapon": "تجهیز سلاح",
        "ExitDrone": "خروج از پهپاد",
        "ExtraLarge": "خیلی بزرگ",
        "ExtraSmall": "خیلی کوچک",
        "FOV": "میدان دید",
        "FSRBalanced": "متعادل",
        "FSRPerformance": "کارایی",
        "FSRQuality": "کیفیت",
        "FSRUltraPerformance": "کارایی حداکثری",
        "FieldOfView": "میدان دید",
        "FireWeapon": "شلیک سلاح",
        "FocalDistance": "فاصله کانونی",
        "FocusOnTarget": "قفل روی هدف",
        "FoliageQuality": "کیفیت پوشش گیاهی",
        "FullScreen": "تمام‌صفحه",
        "GameMenu": "منوی بازی",
        "GameplayOption": "تنظیمات گیم‌پلی",
        "Gamma_Instruction": "روشنایی را طوری تنظیم کنید که نشان‌های کایندرد به‌سختی دیده شوند.",
        "General": "عمومی",
        "GeneralCapitalized": "عمومی",
        "GraphicsProfile": "پروفایل گرافیکی",
        "GraphicsQuality_Caps": "کیفیت گرافیکی",
        "GraphicsQuality_Splitscreen_Caps": "صفحه تقسیم‌شده",
        "Grapple": "قلاب",
        "HardwareLightingEffects": "نورپردازی سخت‌افزاری",
        "Interact": "تعامل",
        "InteractMeleeLasso": "تعامل / ضربه نزدیک / (نگه داشتن) کمند",
        "InvertXAxis_Camera": "معکوس کردن محور X (دوربین)",
        "InvertYAxis_Camera": "معکوس کردن محور Y (دوربین)",
        "Jump": "پرش",
        "JumpGlide": "پرش / سر خوردن در هوا",
        "Large": "بزرگ",
        "Lives": "جان‌ها:",
        "LookUpDown": "نگاه به بالا / پایین",
        "Lots": "زیاد",
        "MISC": "متفرقه",
        "MagicBulletAiming_Controller": "نشانه‌گیری هوشمند",
    },
    "GlobalMenusStringTable": {
        "AcceptAndSign": "پذیرش و امضا",
        "Accept_Caps": "پذیرش",
        "AccountPicker": "انتخاب حساب",
        "Acquired_Caps": "به دست آمد",
        "Activate": "فعال‌سازی",
        "Activated": "فعال شد",
        "Ad_Caps": "تبلیغ",
        "Age": "سن: نامشخص",
        "AlienSampleRequired": "نمونه بیگانه مورد نیاز است",
        "AllSaves_EmptyList": "برای ایجاد فایل ذخیره، یک بازی جدید شروع کنید",
        "AllSaves_Title": "تمام فایل‌های ذخیره",
        "Alternate": "جایگزین",
        "AlternateSelectText": "انتخاب جایگزین",
        "Aluminum_Caps": "آلومینیوم",
        "Apply": "اعمال",
        "AreYouSureExit": "مطمئنید می‌خواهید خارج شوید؟",
        "AreYouSureQM": "مطمئنید؟",
        "AreaDiscovered": "منطقه کشف شد",
        "ArtBook": "کتاب هنری دیجیتال",
        "AttachedFile_Email": "فایل پیوست",
        "Available": "در دسترس",
        "AvailableInTheComputer_Caps": "موجود در کامپیوتر",
        "AvailableInTheHabitat_caps": "موجود در زیستگاه",
        "AvailableInThePrinter_Caps": "موجود در چاپگر",
        "AvailableInTheWardrobe_Caps": "موجود در کمد لباس",
        "Average": "متوسط",
        "AwardedCash": "پول دریافت کردید!",
        "BlueprintAcquired": "طرح ساخت به دست آمد",
        "BlueprintRevealed": "طرح ساخت کشف شد",
        "Boost": "شتاب",
        "Boost_Caps": "شتاب",
        "Born": "تولد: نامشخص",
        "BuildAdvancedOffensiveResearchLab": "برای پژوهش روی این موجود، آزمایشگاه تهاجمی پیشرفته بسازید",
        "BuildCreaturePen": "برای پژوهش روی موجودات یک قفس بسازید",
        "BuildMode": "حالت ساخت‌وساز",
        "CancelSignIn": "لغو ورود",
        "CancelText": "انصراف",
        "Cancel_Caps": "انصراف",
        "CannotBuildHere": "این‌جا نمی‌توان ساخت",
        "CannotPlaceItem": "قرار دادن آیتم ممکن نیست",
        "Carbon_Caps": "کربن",
        "Cash_Caps": "پول",
        "Challenges_Caps": "چالش‌ها",
        "ChangeColor": "تغییر رنگ",
        "ChangeYourProfilePicture": "تغییر تصویر پروفایل",
        "Character": "شخصیت",
        "ClassicGameMode": "کلاسیک",
        "ClearValues": "پاک کردن",
        "Close": "بستن",
        "Collected_Caps": "جمع‌آوری شد",
        "Collectible": "کلکسیونی",
        "Color": "رنگ",
        "ColorPicker": "انتخاب رنگ",
        "ComingSoon": "به‌زودی",
        "Commercials_Caps": "تبلیغات",
        "Complete_Caps": "تکمیل شد",
        "Confirm": "تأیید",
        "Congrats": "تبریک!",
        "ConnectedPlayers": "بازیکنان متصل",
        "CoopOnline": "دونفره آنلاین",
        "CoordinatesDecrypted": "مختصات رمزگشایی شد",
        "CorporateProfile": "پروفایل شرکتی",
        "CorporateProperties": "اموال شرکت",
        "Corporate_Caps": "شرکتی",
        "Crafted": "ساخته شد",
        "Crafted_Caps": "ساخته شد",
        "Crafted_Colon": "ساخته شد:",
        "CraftingBlueprint": "طرح ساخت",
        "CreateAccountOrSignIn": "ساخت حساب یا ورود",
        "CreateNewAccount": "ساخت حساب جدید",
        "Creature": "موجود",
        "CreatureCategoryDistance": "{displayname}\r\n{cat}\r\n{distance} متر",
        "CreatureNone": "موجود: هیچ",
        "CreatureResearchHasBegun": "پژوهش روی موجود آغاز شد!",
        "CreatureResearchIsComplete": "پژوهش روی موجود کامل شد!",
        "Creatures": "موجودات",
        "CreaturesCaptured": "موجودات گرفته‌شده",
        "Credits": "سازندگان",
        "CrossPlatformMultiplayer": "چندپلتفرمه آنلاین",
        "Crossplay": "بازی مشترک",
        "CrossplayFriends": "دوستان مشترک",
        "CrossplayInvites": "دعوت‌های بازی مشترک",
        "Deactivate": "غیرفعال‌سازی",
        "Deactivated": "غیرفعال شد",
        "Default": "پیش‌فرض",
        "DeleteSave": "حذف ذخیره",
        "Delete_Caps": "حذف",
        "DeliveredTo": "اهدا شده به",
        "Depths": "اعماق",
        "DigitalSignatureRequired": "امضای دیجیتال الزامی است",
        "Diploma_Caps": "ارتقای شغلی",
        "Diploma_NewLevelTitle": "سطح دسترسی جدید",
        "DisableCrossplay": "غیرفعال کردن بازی مشترک",
        "Dive_Caps": "شیرجه",
        "DoYouWantToUpdate": "می‌خواهید به‌روزرسانی کنید؟",
        "DownloadDLC": "برای باز کردن این محتوا بسته رایگان را دانلود کنید!",
        "Drone": "پهپاد",
        "EKO_Caps": "اکو",
        "Echolocation": "بررسی محیط",
        "EkoData": "داده‌های اکو",
        "EkoNewVoiceUpgrade": "حالا می‌توانید صدای اکوی خود را ارتقا دهید!",
    },
    "DTB_VoiceOver_ScriptLines_Subtitles": {
        # Public / Global EKO Lines (trigger everywhere in game)
        "VO_EKO_PlayerRespawnAfterDeath_01": "و... برگشتیم! می‌دونی که عملاً نامیرایی، نه؟ یعنی بدنت. ذهنت اما... شاید نه؟",
        "VO_EKO_PlayerRespawnAfterDeath_02": "خب، حتماً حس خیلی ناخوشایندی داشته.",
        "VO_EKO_PlayerRespawnAfterDeath_03": "و... برگشتیم!",
        "VO_EKO_PlayerRespawnAfterDeath_BeforeActivatingHabitat_01": "خب این زودتر از چیزی که فکر می‌کردم اتفاق افتاد. مهم نیست، از یه کم دی‌ان‌ای اضافه و گوشت‌های ریخته توی ساحل دوباره سرهمت کردم. مطمئنم خوب می‌شی!",
        "VO_EKO_CaptureCreature_Generic_01": "و... مستقیم رفت سمت پایگاه! دیگه صبرم تموم شده مثل یه پینیاتای تپل بازش کنم!",
        "VO_EKO_CaptureCreature_Generic_02": "آفرین! عجب نمونه‌ی خوبی.",
        "VO_EKO_CaptureCreature_Generic_03": "امروز نه، هیولا!",
        "VO_EKO_CaptureCreature_Generic_04": "بوم! مستقیم رفت خونه.",
        "VO_EKO_CaptureCreature_Generic_05": "گرفتمش!",
        "VO_EKO_TryExitHabitat_NeedToWatchVideo_Generic_01": "بدم میاد این‌طوری گیر بدم، ولی تا پیام نمایشگر اصلی را نبینی واقعاً نمی‌تونی بری بیرون. البته می‌تونی پخشش کنی و بری، ولی یعنی اصلاً برات مهم نیست چه خبره!",
        "VO_EKO_TryExitHabitat_NeedToWatchVideo_Generic_02": "نه! نمی‌تونم بذارم بری. باید اون ویدیو را ببینیم... یا حداقل شروعش کنی و ردش کنی.",
        "VO_EKO_TryExitHabitat_NeedToWatchVideo_Generic_03": "یه ویدیو هست که اول باید ببینیش!",
        "VO_EKO_TryExitHabitat_NeedToWatchVideo_01": "آره، گفتم که تا اون ویدیو را نبینی نمی‌تونم در را باز کنم. شاید اخراج شده باشیم، ولی کد آلتا هنوز اجازه نمی‌ده در را باز کنم!",
        "VO_EKO_TryExitHabitat_NeedToStartFirstResearch_01": "پژوهش را شروع نکردی! باید وارد شی و بگی کدوم موجود را کالبدشکافی، تحلیل و بعد دوباره سرهم کنیم.",
        "VO_EKO_TryExitHabitat_NeedToReadScienceQuestEmail_01": "واقعاً بهتره قبل از بیرون رفتن اون ایمیل روی کامپیوتر را بخونی. اصرار دارم... به دلایلی!",
        "VO_EKO_BaseEvent_BodySnatchers_Start_01": "خب، الان نگاه نکن، ولی انگار ده‌ها نسخه از... خودت... دور زیستگاهمون هستن. می‌رم ببینم چه خبره، ولی محض احتیاط بهتره شروع کنی به از بین بردن این کلون‌های عجیب.",
        "VO_EKO_BaseEvent_BodySnatchers_DestroyedHalfOfDummies_01": "همین‌طور بشکنشون! نمی‌خوای یه صبح بیدار شی و ببینی زنده شدن و یکی‌شون بالای سرت وایساده تا جات را بگیره.",
        "VO_EKO_BaseEvent_BodySnatchers_DestroyedLastDummy_01": "اینم آخرینش! مثل این‌که توی دستگاه چاپ بدنِ زیستگاهت یه خطای چاپی پیش اومده و این نسخه‌های نیمه‌کاره‌ی خودت را بالا آورده. خدا را شکر ذهنت را دانلود نکرده... احتمالاً.",
        "VO_EKO_BaseEvent_VerminInfestation_Start_01": "خب انگار خونه‌مون دچار هجوم آفات شده. نمی‌دونم چی شده، ولی ارزش پاک‌سازی داره.",
        "VO_EKO_BaseEvent_VerminInfestation_ClearedHalfVermin_01": "فکر کنم نصفشون رفتن. بین خودمون بمونه، از این‌که آلتا این‌قدر دور از زمین هنوز روی چیزها اثر می‌ذاره اصلاً حس خوبی ندارم... یه بررسی کامل سیستم انجام می‌دم.",
        "VO_EKO_BaseEvent_VerminInfestation_ClearedAllVermin_01": "خب، فکر کنم آخرینش هم رفت. همه‌چیز دوباره برق می‌زنه... یا حداقل به کثیفی قبل نیست.",
        # Gunther Harrison — Cold, bureaucratic corporate antagonist (uses شما/تو coldly)
        "VO_GUNTHER_BaseEvent_BodySnatchers_Destroyed1stDummy_01": "باز هم منم، گانتر هریسون! امیدوارم از این کلون‌های کوچولویی که فرستادیم خوشت بیاد. یک استعاره‌ست! تو قابل جایگزینی هستی. ارزان. یک‌بارمصرف. با این رفتارت خودت را نابود می‌کنی! دیگه سر به سر خرس نذار!",
        "VO_GUNTHER_BaseEvent_BodySnatchers_DestroyedLastDummy2_01": "این را آخرین هشدارت بدون! دست از جمع‌آوری بی‌وقفه‌ی مدارک بردار! دیگه بهت هشدار نمی‌دم!",
        "VO_GUNTHER_BaseEvent_VerminInfestation_ApproachAltaClue_01": "درسته! این کار آلتاست! امیدوارم از هدیه‌ی کوچیکمون لذت ببری. فقط نمونه‌ای از دسترس آلتاست! با ما در بیفتی، به ضرر خودت تموم می‌شه.",
        "VO_GUNTHER_BaseEvent_VerminInfestation_ClearedAllVermin2_01": "فقط یادآوری کنم که برای تسلیم شدن هیچ‌وقت دیر نیست. این یکی از اون مشکلات نادریه که با هیچ کاری نکردن حل می‌شه! آلتا را فراموش کن، از زندگیت لذت ببر، راحت و در امان باش.",
    },
}

TAG_RE = re.compile(r"\{[a-zA-Z0-9_]+\}|<action\s+id=\"[^\"]+\"/>")

with open(IN_JSON, encoding="utf-8") as f:
    doc = json.load(f)

added = 0
tag_errors = []
for ns in doc["namespaces"]:
    n = ns["namespace"]
    if n not in EXTRA_TRANSLATIONS:
        continue
    tmap = EXTRA_TRANSLATIONS[n]
    for k in ns["keys"]:
        if k["key"] in tmap:
            src_tags = sorted(TAG_RE.findall(k["value"]))
            dst_tags = sorted(TAG_RE.findall(tmap[k["key"]]))
            if src_tags != dst_tags:
                # Allow if original already matches en_game_locres
                tag_errors.append((n, k["key"], src_tags, dst_tags))
            k["value"] = tmap[k["key"]]
            added += 1

print(f"Applied {added} Global Menu / Options / Public VO Persian strings!")
if tag_errors:
    print("TAG WARNINGS:", tag_errors)
    sys.exit(1)

with open(IN_JSON, "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, indent=2)

# Verify Vazirmatn + RTL/BiDi + repack
subprocess.check_call([sys.executable, os.path.join(BASE, "scripts", "apply_vazir_and_rtl.py")])
