#!/usr/bin/env python3
"""
Generates a standalone offline HTML preview page (work/persian_preview.html)
using the exact bundled Vazirmatn v33.003 font and all 36 tiny-ava v2 (Mana) WAV files
so the user can inspect Persian RTL rendering, typography, and voice audio without launching the game.
"""
import html
import json
import os

BASE = r"C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod"
MANIFEST = os.path.join(BASE, "work", "ch1_voice_manifest.json")
RTL_JSON = os.path.join(BASE, "work", "fr_ca_ch1_rtl.json")
EN_JSON = os.path.join(BASE, "work", "en_game_locres.json")
OUT_HTML = os.path.join(BASE, "work", "persian_preview.html")

with open(MANIFEST, encoding="utf-8") as f:
    voices = json.load(f)

with open(RTL_JSON, encoding="utf-8") as f:
    fa_doc = json.load(f)
with open(EN_JSON, encoding="utf-8") as f:
    en_doc = json.load(f)

fa_map = {}
en_map = {}
for ns in fa_doc["namespaces"]:
    for k in ns["keys"]:
        fa_map[(ns["namespace"], k["key"])] = k["value"]
for ns in en_doc["namespaces"]:
    for k in ns["keys"]:
        en_map[(ns["namespace"], k["key"])] = k["value"]

# Build UI mockup sample list
def sample(ns, key):
    return html.escape(fa_map.get((ns, key), en_map.get((ns, key), "")))

# Build playable voice cards
voice_cards = []
for v in voices:
    key = v["key"]
    speaker = v["speaker"]
    fa = html.escape(v["fa_text"])
    en = html.escape(en_map.get(("DTB_VoiceOver_ScriptLines_Subtitles", key), ""))
    dur = v["duration_sec"]
    rel_wav = "voice_ch1_24k/" + os.path.basename(v["wav_24k"])
    badge_cls = "badge-eko" if speaker == "EKO" else "badge-eva"
    voice_cards.append(f"""
    <div class="card" data-speaker="{speaker}" data-text="{fa.lower()} {en.lower()} {key.lower()}">
      <div class="card-head">
        <span class="badge {badge_cls}">{speaker}</span>
        <span class="meta">{html.escape(key)}</span>
        <span class="dur">{dur:.2f}s</span>
      </div>
      <div class="fa-line" dir="rtl">{fa}</div>
      {f'<div class="en-line" dir="ltr">{en}</div>' if en else ''}
      <audio controls preload="none" src="{rel_wav}"></audio>
    </div>""")

# Build Gunther / IntroV2 text-only spotlight cards
spotlight_keys = [
    ("DTB_VoiceOver_ScriptLines_Subtitles", "VO_EKO_M01_Intro_NewGameStart_01", "EKO"),
    ("DTB_VoiceOver_ScriptLines_Subtitles", "VO_EKO_M01_IntroV2_DoubleJumpBlocker_IntroScanEverything_01", "EKO"),
    ("DTB_VoiceOver_ScriptLines_Subtitles", "VO_GUNTHER_BaseEvent_BodySnatchers_Destroyed1stDummy_01", "GUNTHER"),
    ("DTB_VoiceOver_ScriptLines_Subtitles", "VO_GUNTHER_BaseEvent_VerminInfestation_ClearedAllVermin2_01", "GUNTHER"),
    ("Quest/QUEST_100_Substates", "UnlockWeaponGameUIDescription", "UI / QUEST"),
    ("OfficialDemoStringTable", "InfoStation_BounceCreature_Text", "TUTORIAL / BiDi"),
]
spot_cards = []
for ns, k, label in spotlight_keys:
    fa_raw = fa_map.get((ns, k), "")
    fa_fmt = html.escape(fa_raw).replace("\r\n", "<br>").replace("\n", "<br>")
    fa_fmt = fa_fmt.replace('&lt;action id=&quot;', '<span class="btn-tag">[').replace('&quot;/&gt;', ']</span>')
    en_fmt = html.escape(en_map.get((ns, k), "")).replace("\r\n", "<br>").replace("\n", "<br>")
    spot_cards.append(f"""
    <div class="card">
      <div class="card-head">
        <span class="badge badge-ui">{label}</span>
        <span class="meta">{html.escape(ns)} :: {html.escape(k)}</span>
      </div>
      <div class="fa-line" dir="rtl">{fa_fmt}</div>
      <div class="en-line" dir="ltr">{en_fmt}</div>
    </div>""")

page = f"""<!doctype html>
<html lang="fa">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>ROTSP Persian Mod — Offline Text & Voice Preview</title>
  <style>
    @font-face {{
      font-family: 'VazirmatnGame';
      src: url('../tools/vazirmatn/unpacked/misc/UI/fonts/ttf/Vazirmatn-UI-Regular.ttf') format('truetype');
      font-weight: 400;
    }}
    @font-face {{
      font-family: 'VazirmatnGame';
      src: url('../tools/vazirmatn/unpacked/misc/UI/fonts/ttf/Vazirmatn-UI-SemiBold.ttf') format('truetype');
      font-weight: 600;
    }}
    :root {{
      --bg: #0f141d;
      --panel: #171f2c;
      --border: #2a364b;
      --accent: #ff8a2b;
      --teal: #34d3c7;
      --text: #f3f6fb;
      --muted: #96a4ba;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; padding: 24px;
      background: var(--bg); color: var(--text);
      font-family: 'VazirmatnGame', system-ui, sans-serif;
    }}
    .wrap {{ max-width: 980px; margin: 0 auto; }}
    header {{
      background: linear-gradient(135deg, #1b2738, #141b26);
      border: 1px solid var(--border);
      border-radius: 16px; padding: 22px 26px; margin-bottom: 24px;
    }}
    h1 {{ margin: 0 0 8px; font-size: 24px; color: var(--accent); }}
    h2 {{ margin: 28px 0 12px; font-size: 18px; color: var(--teal); }}
    .sub {{ color: var(--muted); font-size: 14px; line-height: 1.7; }}
    .menu-mock {{
      display: flex; flex-wrap: wrap; gap: 10px; justify-content: center;
      background: #101722; border: 1px dashed var(--accent);
      border-radius: 12px; padding: 18px; direction: rtl;
    }}
    .menu-btn {{
      background: var(--accent); color: #10141b; font-weight: 600;
      padding: 10px 22px; border-radius: 8px; font-size: 15px;
    }}
    .menu-btn.sec {{ background: #243247; color: var(--text); border: 1px solid var(--border); }}
    .toolbar {{
      display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 14px; align-items: center;
    }}
    input[type="search"], select {{
      background: var(--panel); color: var(--text);
      border: 1px solid var(--border); border-radius: 8px;
      padding: 9px 12px; font-family: inherit; font-size: 14px;
    }}
    input[type="search"] {{ flex: 1; min-width: 220px; }}
    .card {{
      background: var(--panel); border: 1px solid var(--border);
      border-radius: 12px; padding: 16px 18px; margin-bottom: 12px;
    }}
    .card-head {{
      display: flex; align-items: center; gap: 10px; margin-bottom: 10px; flex-wrap: wrap;
    }}
    .badge {{
      font-size: 11px; font-weight: 600; padding: 3px 9px; border-radius: 99px;
      letter-spacing: .3px;
    }}
    .badge-eko {{ background: rgba(52,211,199,.18); color: var(--teal); }}
    .badge-eva {{ background: rgba(255,138,43,.2); color: var(--accent); }}
    .badge-ui {{ background: rgba(147,197,253,.18); color: #93c5fd; }}
    .meta {{ color: var(--muted); font-size: 12px; font-family: monospace; flex: 1; }}
    .dur {{ color: var(--muted); font-size: 12px; }}
    .fa-line {{ font-size: 18px; line-height: 1.9; font-weight: 600; margin-bottom: 8px; }}
    .en-line {{ font-size: 13px; color: var(--muted); line-height: 1.5; margin-bottom: 10px; font-family: system-ui, sans-serif; }}
    .btn-tag {{
      display: inline-block; background: #26354d; color: var(--accent);
      padding: 1px 7px; border-radius: 5px; font-size: 13px; margin: 0 3px;
      direction: ltr; unicode-bidi: isolate;
    }}
    audio {{ width: 100%; height: 38px; margin-top: 4px; }}
    footer {{ text-align: center; color: var(--muted); font-size: 12px; margin-top: 28px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <h1 dir="rtl">انتقام سیاره وحشی — پیش‌نمایش فارسی (متن + صدا)</h1>
      <div class="sub" dir="rtl">
        فونت: <b>Vazirmatn v33.003</b> (همان فایل داخل پک بازی) &nbsp;|&nbsp;
        صدا: <b>tiny-ava v2 — Mana</b> (۳۶ فایل صوتی ۲۴ kHz) &nbsp;|&nbsp;
        کل متن‌های ترجمه‌شده: <b>۴۹۶ رشته</b> (زبان انگلیسی دست‌نخورده!)
      </div>
    </header>

    <h2 dir="rtl">۱. پیش‌نمایش منوی اصلی (Vazirmatn RTL)</h2>
    <div class="menu-mock">
      <div class="menu-btn">{sample("GlobalMenusStringTable", "Play")}</div>
      <div class="menu-btn sec">{sample("GlobalMenusStringTable", "Continue_Caps")}</div>
      <div class="menu-btn sec">{sample("GlobalMenusStringTable", "Options")}</div>
      <div class="menu-btn sec">{sample("OfficialDemoStringTable", "ButtonText_PlayAbilitiesDemo")}</div>
      <div class="menu-btn sec">{sample("GlobalMenusStringTable", "Quit")}</div>
      <div class="menu-btn sec">{sample("UI/OptionsMenu", "French")}</div>
    </div>

    <h2 dir="rtl">۲. نمونه متن‌های بازی، گوینده‌ها و تگ‌های ترکیبی (BiDi / RLM)</h2>
    {''.join(spot_cards)}

    <h2 dir="rtl">۳. پیش‌نمایش ۳۶ صدای فارسی (tiny-ava v2 / Mana)</h2>
    <div class="toolbar">
      <input id="q" type="search" placeholder="جستجو در متن فارسی یا انگلیسی..." dir="rtl" />
      <select id="spk">
        <option value="ALL">All Speakers (36)</option>
        <option value="EKO">EKO</option>
        <option value="EVA_PEDANTICA">EVA_PEDANTICA</option>
      </select>
    </div>
    <div id="voices">
      {''.join(voice_cards)}
    </div>

    <footer>
      Powered by <a style="color:var(--teal)" href="https://huggingface.co/mehdi-hf/tiny-ava">tiny-ava (Mehdi Allahyari / OncillaAI)</a> ·
      Font: <a style="color:var(--teal)" href="https://github.com/rastikerdar/vazirmatn">Vazirmatn v33.003</a>
    </footer>
  </div>

  <script>
    const q = document.getElementById('q');
    const spk = document.getElementById('spk');
    const cards = Array.from(document.querySelectorAll('#voices .card'));
    function filter() {{
      const term = q.value.trim().toLowerCase();
      const s = spk.value;
      for (const c of cards) {{
        const okSpk = (s === 'ALL' || c.dataset.speaker === s);
        const okTxt = (!term || c.dataset.text.includes(term));
        c.style.display = (okSpk && okTxt) ? '' : 'none';
      }}
    }}
    q.addEventListener('input', filter);
    spk.addEventListener('change', filter);
  </script>
</body>
</html>
"""

with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(page)
print(f"Created offline preview -> {OUT_HTML} ({len(voices)} playable voices)")
