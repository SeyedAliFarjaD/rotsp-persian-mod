#!/usr/bin/env python3
"""Build offline HTML preview of all completed Gemini 3.8 acted Persian WAVs."""
import glob, html, json, os

BASE = r"C:\Users\AliFarjad\.gemini\antigravity\scratch\rotsp-persian-mod"
wavs = sorted(glob.glob(os.path.join(BASE, "work", "voice_gemini_acted_24k", "*.wav")))
with open(os.path.join(BASE, "work", "ch1_voice_manifest.json"), encoding="utf-8") as f:
    man = {m["key"]: m for m in json.load(f)}

cards = []
for wp in wavs:
    key = os.path.splitext(os.path.basename(wp))[0]
    m = man.get(key, {})
    fa = html.escape(m.get("fa_text", key))
    spk = m.get("speaker", "EKO")
    sz = os.path.getsize(wp) // 1024
    cards.append(
        f'<div class="card"><div class="head"><span class="badge">{spk}</span>'
        f'<span class="meta">{key} ({sz} KB)</span></div>'
        f'<div class="fa" dir="rtl">{fa}</div>'
        f'<audio controls src="voice_gemini_acted_24k/{os.path.basename(wp)}"></audio></div>'
    )

page = f"""<!doctype html>
<html lang="fa"><head><meta charset="utf-8"/>
<title>Gemini Acted Persian Voices ({len(wavs)})</title>
<style>
@font-face {{ font-family:'VazirmatnGame'; src:url('../tools/vazirmatn/unpacked/misc/UI/fonts/ttf/Vazirmatn-UI-SemiBold.ttf') format('truetype'); font-weight:600; }}
body{{margin:0;padding:28px;background:#0f141d;color:#f3f6fb;font-family:'VazirmatnGame',system-ui,sans-serif}}
.wrap{{max-width:860px;margin:0 auto}}
h1{{color:#34d3c7;font-size:22px;margin-bottom:6px}}
p{{color:#96a4ba;font-size:14px}}
.card{{background:#171f2c;border:1px solid #2a364b;border-radius:12px;padding:16px 18px;margin-bottom:12px}}
.head{{display:flex;gap:10px;align-items:center;margin-bottom:8px}}
.badge{{background:rgba(52,211,199,.18);color:#34d3c7;font-size:11px;padding:3px 9px;border-radius:99px}}
.meta{{color:#96a4ba;font-size:12px;font-family:monospace}}
.fa{{font-size:18px;line-height:1.9;margin-bottom:10px}}
audio{{width:100%;height:36px}}
</style></head><body><div class="wrap">
<h1 dir="rtl">پیش‌نمایش صداهای بازیگری‌شده فارسی (Gemini 3.8 TTS)</h1>
<p dir="rtl">{len(wavs)} خط آماده با کارگردانی بازیگری تهرانی و حس ماجراجویی (ترکیب <code>flash-tts</code> و <code>flash-lite-tts</code>).</p>
{''.join(cards)}
</div></body></html>
"""

out = os.path.join(BASE, "work", "gemini_acted_preview.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(page)
print(f"Wrote {out} with {len(wavs)} acted Gemini clips!")
