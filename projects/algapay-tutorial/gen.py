#!/usr/bin/env python3
"""Собирает hyperframes/index.html и audio/cues.json из edit/out/timeline.json."""
import json, subprocess
from pathlib import Path
import sys
P = Path(__file__).parent
LANG = sys.argv[1] if len(sys.argv) > 1 else "ru"
SFX = "" if LANG == "ru" else "_" + LANG
HF = P/("hyperframes" + SFX)
STR = {
 "ru": dict(title="AlgaPay · как вывести деньги", p0="AlgaPay · инструкция", p1="Часть 1 · привязка карты", p2="Часть 2 · вывод денег",
   hook="Вывод доступен.<br>Что дальше?", c1="Профиль → Мои счета", c2="Добавить → Банковская карта", c3="Данные карты → Сохранить",
   c4="Код из СМС → Подтвердить", c5="✓ Карта привязана", c6="Получить оплату", c7="Сумма и карта → Подтвердить",
   c8="Подписать → код из СМС", c9="✓ Деньги на карте",
   pl1="Привязать карту", pl1s="только один раз", pl2="Выводить деньги", pl2s="сколько угодно раз, без повторной привязки",
   badge="✓ Карта любого банка", badges="Kaspi · Halyk · Forte · Jusan · Freedom и другие",
   end1="Готово! Деньги<br>на вашей карте", end2="Сохраните, чтобы не потерять"),
 "kz": dict(title="AlgaPay · ақшаны қалай шығару", p0="AlgaPay · нұсқаулық", p1="1-бөлім · картаны қосу", p2="2-бөлім · ақша шығару",
   hook="Шығару қолжетімді.<br>Әрі қарай не істейміз?", c1="Профиль → Мои счета", c2="Добавить → Банковская карта", c3="Карта деректері → Сохранить",
   c4="СМС коды → Подтвердить", c5="✓ Карта қосылды", c6="Получить оплату", c7="Сома мен карта → Подтвердить",
   c8="Подписать → СМС коды", c9="✓ Ақша картада",
   pl1="Картаны қосу", pl1s="тек бір рет", pl2="Ақша шығару", pl2s="қанша рет болса да, қайта қоспай",
   badge="✓ Кез келген банктің картасы", badges="Kaspi · Halyk · Forte · Jusan · Freedom және т.б.",
   end1="Дайын! Ақша<br>картаңызда", end2="Жоғалтпау үшін сақтап қойыңыз"),
}[LANG]
TL = json.load(open(P/("edit/out" + SFX)/"timeline.json")); S = {s["id"]: s for s in TL["segments"]}
END = round(TL["total"], 2)
BASE = {s["id"]: s for s in json.load(open(P/"edit/out/timeline.json"))["segments"]}   # RU — под неё размечены HL/CAM
SH = {k: S[k]["hold_start"] - BASE[k]["hold_start"] for k in S}
K = 1560/1280; PX, PY = round(540-592*K/2), 340          # телефон на экране
def scr(x, y): return PX + x*K, PY + y*K
# камера: сегмент → [(сек от начала сегмента, масштаб, y точки записи, куда её поставить на экране)]
CAM = {"hook": [(0,1.15,330,760)], "prof": [(0,1.0,700,960),(1.0,1.0,1184,1330)], "acc": [(0,1.1,450,900)],
       "add": [(0,1.0,1174,1330)], "card": [(0.4,1.15,250,700)], "form": [(0,1.2,560,950)],
       "kaspi": [(0,1.2,700,950)], "forte": [(0,1.2,480,900)], "upd": [(0,1.0,1214,1320)],
       "mine": [(0,1.25,310,800)], "home": [(0,1.25,360,820)], "wd": [(0,1.25,380,850)],
       "sign": [(0,1.0,1160,1320),(3.0,1.2,420,850)], "done": [(0,1.15,300,820),(2.0,1.15,200,760)]}
# подсветки: сегмент, (x,y,w,h) в пикселях записи, от, до (сек от начала сегмента), момент тапа (сек) или None
HL = [
 ("hook", (24,296,440,84), .8, 4.6, None), ("hook", (52,388,489,73), 2.4, 4.6, None),
 ("prof", (480,1135,110,98), 1.3, 2.85, 2.85),
 ("acc",  (25,561,541,101), .4, 3.15, 3.15),
 ("add",  (199,1142,194,64), .1, 1.35, 1.35),
 ("card", (25,182,543,95), .6, 1.85, 1.85),
 ("form", (67,413,461,301), 1.0, 4.0, None), ("form", (129,745,334,63), 4.0, 7.4, 7.4),
 ("kaspi",(25,632,545,108), .2, 2.0, None), ("kaspi", (25,760,545,72), 2.0, 3.9, 3.9),
 ("forte",(70,520,455,56), .3, 1.8, None),
 ("upd",  (34,1180,524,68), .4, 1.55, 1.55),
 ("mine", (20,265,552,100), .2, 2.6, None),
 ("home", (24,296,440,84), .5, 3.2, None), ("home", (52,388,489,73), 3.2, 6.0, 6.0),
 ("wd",   (33,198,525,99), 0, 1.5, None), ("wd", (33,355,525,92), 1.5, 2.5, None), ("wd", (23,517,544,73), 2.3, 3.25, 3.25),
 ("sign", (30,1127,532,73), .2, 2.65, 2.65), ("sign", (25,330,545,130), 3.3, 8.4, None),
 ("done", (60,170,472,235), .3, 2.0, None), ("done", (8,52,578,104), 2.2, 5.6, None),
]
CAP = [  # (с, по, подзаголовок-часть, текст)
 (0, S["hook"]["end"], STR["p0"], STR["hook"]),
 (S["prof"]["start"], S["acc"]["end"], STR["p1"], STR["c1"]),
 (S["add"]["start"], S["card"]["end"], STR["p1"], STR["c2"]),
 (S["form"]["start"], S["form"]["end"], STR["p1"], STR["c3"]),
 (S["kaspi"]["start"], S["kaspi"]["end"], STR["p1"], STR["c4"]),
 (S["forte"]["start"], S["mine"]["end"], STR["p1"], STR["c5"]),
 (S["home"]["start"], S["home"]["end"], STR["p2"], STR["c6"]),
 (S["wd"]["start"], S["wd"]["end"], STR["p2"], STR["c7"]),
 (S["sign"]["start"], S["sign"]["end"], STR["p2"], STR["c8"]),
 (S["done"]["start"], END-3.2, STR["p2"], STR["c9"]),
]
ENDCARD = END - 3.2
VO = {"T1": .3, "T2": S["prof"]["start"]+.4, "T3": S["add"]["start"]-.35, "T4": S["form"]["start"]+.85,
      "T5": S["kaspi"]["start"]+.2, "T6": S["mine"]["start"]+.1, "T7": S["home"]["start"]+.3, "T8": S["wd"]["start"]+.2,
      "T9": S["sign"]["start"]+.8, "T10": S["done"]["start"]+.8, "T11": ENDCARD+.35}
# ---------- аудио ----------
cfg = json.load(open(P/("audio/cues" + SFX + ".json"))); cfg["duration"] = END
for ln in cfg["lines"]: ln["start"] = round(VO[ln["id"]], 2); ln.setdefault("gain_db", 0)
taps = [S[h[0]]["start"] + h[4] + SH[h[0]] - .12 for h in HL if h[4] is not None]
sfx = [dict(file="pop", at=round(t, 2), gain_db=-19) for t in taps]
sfx += [dict(file="whoosh-short", at=round(S[k]["start"], 2), gain_db=-22) for k in ("prof", "home")]
sfx += [dict(file="chime", at=round(S["mine"]["start"]+.45, 2), gain_db=-19),
        dict(file="notification", at=round(S["done"]["start"]+2.0, 2), gain_db=-17),
        dict(file="chime", at=round(ENDCARD+.15, 2), gain_db=-22)]
cfg["sfx"] = sfx
cfg["sfx_peak_db"] = {"chime": -9.3, "coin_collect": -4.4, "notification": -2.7, "pop": -3.2, "whoosh-short": -2.1}
cfg["sfx_lowpass"] = 7000
cfg["music"] = {"file": "music/bgm.mp3", "gain_db": -19, "fade_out_at": END-1.5, "duck": {"threshold": .02, "ratio": 6, "attack": 15, "release": 350}}
cfg["master"] = {"lufs": -14, "true_peak": -1.5}
json.dump(cfg, open(P/("audio/cues" + SFX + ".json"), "w"), ensure_ascii=False, indent=1)
# ---------- HTML ----------
js = []
def T(x): return round(x, 3)
SEP = '<span class="sep"><svg viewBox="0 0 40 40" width="40" height="40"><circle cx="20" cy="20" r="20" fill="#FFD54A"/><path d="M15 11 L25 20 L15 29" fill="none" stroke="#14161B" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg></span>'
def capfmt(txt):
    plain = txt.replace("<br>", "\n")
    longest = max(len(l) for l in plain.split("\n"))
    fs = min(66, int(860 / (longest * 0.6)))
    return fs, txt.replace(" → ", SEP)
for i, (sid, (x, y, w, h), a, b, tap) in enumerate(HL):
    s = S[sid]; d0 = SH[sid]; a = a + (d0 if a > 0 else 0); b += d0; tap = None if tap is None else tap + d0
    t0 = s["start"] + a; t1 = s["start"] + b
    X, Y = scr(x, y); W, Hh = w*K, h*K
    up = (y + h/2) > 900            # стрелка сверху, указывает вниз
    js.append(f"hl({i},{T(X)},{T(Y)},{T(W)},{T(Hh)},{T(t0)},{T(t1)},{'true' if tap is not None else 'false'},{'true' if up else 'false'});")
for i, (a, b, part, txt) in enumerate(CAP):
    fs, html_ = capfmt(txt)
    js.append(f"cap({i},{T(a + (0 if i == 0 else .08))},{T(b - .45)},{json.dumps(part, ensure_ascii=False)},{json.dumps(html_, ensure_ascii=False)},{fs});")
cam = []
for s in TL["segments"]:
    for rel, z, fy, yt in CAM[s["id"]]:
        rel = rel + (SH[s["id"]] if rel > 0 else 0)
        qy = PY + fy*K; dy = yt - 960 - z*(qy - 960)
        t = s["start"] + rel
        if t < .05: cam.append(f"cam({z},{T(dy)},0,0);")
        else: cam.append(f"cam({z},{T(dy)},{T(t-.15)},.6);")
badge_t0, badge_t1 = S["form"]["start"]+.6, S["form"]["end"]-.1
html = f"""<!doctype html>
<html lang="ru"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<title>{STR["title"]}</title>
<script src="vendor/gsap.min.js"></script>
<style>
@font-face{{font-family:Onest;font-weight:800;src:url(assets/onest-cyrillic-800-normal.woff2);unicode-range:U+0400-045F,U+2116}}
@font-face{{font-family:Onest;font-weight:800;src:url(assets/onest-latin-800-normal.woff2);unicode-range:U+0000-00FF,U+2010-2027,U+2192,U+2713,U+00B7,U+00AB,U+00BB,U+20B8}}
@font-face{{font-family:Onest;font-weight:500;src:url(assets/onest-cyrillic-400-normal.woff2);unicode-range:U+0400-045F}}
@font-face{{font-family:Onest;font-weight:800;src:url(assets/onest-cyrillic-ext-800-normal.woff2);unicode-range:U+0460-052F}}
@font-face{{font-family:Onest;font-weight:500;src:url(assets/onest-cyrillic-ext-400-normal.woff2);unicode-range:U+0460-052F}}
@font-face{{font-family:Onest;font-weight:500;src:url(assets/onest-latin-400-normal.woff2);unicode-range:U+0000-00FF,U+2010-2027,U+2192,U+00B7}}
:root{{--g1:#0F1013;--g2:#1C1D22;--yel:#FFD54A;--white:#fff;--ink:#14161B}}
html,body{{margin:0;background:var(--g1)}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Onest,sans-serif;background:radial-gradient(120% 70% at 50% 35%,#34302A 0%,var(--g2) 45%,var(--g1) 100%)}}
.abs{{position:absolute}}
#phone{{position:absolute;left:{PX}px;top:{PY}px;width:{round(592*K)}px;height:{round(1280*K)}px;z-index:2;clip-path:inset(2px round 54px);object-fit:fill}}
#bezel,#marks{{position:absolute;left:{PX}px;top:{PY}px;width:{round(592*K)}px;height:{round(1280*K)}px;pointer-events:none}}
#bezel{{z-index:3}} #marks{{z-index:4;left:0;top:0;width:1080px;height:1920px}}
#shadow{{position:absolute;left:{PX-14}px;top:{PY-14}px;width:{round(592*K)+28}px;height:{round(1280*K)+28}px;border-radius:70px;background:#0A0C10;box-shadow:0 0 0 3px rgba(245,189,4,.55),0 0 40px rgba(245,189,4,.18),0 40px 90px rgba(0,0,0,.6);z-index:1}}
.hl{{position:absolute;border:6px solid var(--yel);border-radius:22px;box-shadow:0 0 0 6px rgba(255,213,74,.25),0 0 30px rgba(255,213,74,.55);opacity:0;box-sizing:border-box}}
.ar{{position:absolute;width:96px;height:112px;opacity:0;filter:drop-shadow(0 8px 10px rgba(0,0,0,.45))}}
.rip{{position:absolute;width:110px;height:110px;margin:-55px 0 0 -55px;border-radius:55px;background:rgba(255,255,255,.38);border:4px solid rgba(255,255,255,.95);box-shadow:0 6px 18px rgba(0,0,0,.35);opacity:0;box-sizing:border-box}}
#top{{position:absolute;left:0;top:0;width:1080px;height:360px;z-index:10;background:linear-gradient(180deg,#0F1013 0%,#121317 80%,rgba(18,19,23,0) 100%)}}
.cap{{position:absolute;left:0;top:130px;width:1080px;text-align:center;opacity:0}}
.part{{display:inline-block;background:var(--yel);color:var(--ink);font-weight:800;font-size:30px;letter-spacing:.5px;text-transform:uppercase;padding:8px 24px 10px;border-radius:26px}}
.txt{{margin:18px auto 0;max-width:900px;color:#fff;font-weight:800;line-height:1.1;letter-spacing:-.5px;white-space:nowrap;text-shadow:0 3px 0 rgba(0,0,0,.25)}}
.sep{{display:inline-block;vertical-align:middle;margin:0 16px;position:relative;top:-4px}} .sep svg{{display:block}}
#logo{{position:absolute;right:110px;top:186px;width:64px;height:64px;border-radius:18px;background:#fff;display:flex;align-items:center;justify-content:center;z-index:11;box-shadow:0 4px 14px rgba(0,0,0,.2)}}
#badge{{position:absolute;left:0;width:1080px;top:{round(PY+250*K)}px;text-align:center;z-index:6;opacity:0}}
#badge div{{display:inline-block;background:#1FAA59;color:#fff;font-weight:800;font-size:44px;padding:16px 34px 20px;border-radius:40px;box-shadow:0 12px 30px rgba(0,0,0,.35)}}
#badge small{{display:block;font-weight:500;font-size:28px;margin-top:6px;opacity:.95}}
.pl{{display:flex;align-items:center;gap:28px;background:#fff;color:var(--ink);border-radius:36px;padding:28px 36px;margin-bottom:28px;box-shadow:0 18px 40px rgba(0,0,0,.35);opacity:0;font-weight:800;font-size:50px;line-height:1.1}}
.pl b{{flex:none;width:96px;height:96px;border-radius:48px;background:var(--yel);font-size:58px;line-height:96px;text-align:center}}
.pl small{{display:block;font-weight:500;font-size:32px;margin-top:6px;color:#3c4048}}
#endc{{position:absolute;inset:0;z-index:20;opacity:0;display:flex;flex-direction:column;align-items:center;justify-content:center;background:radial-gradient(120% 70% at 50% 40%,#34302A 0%,var(--g2) 45%,var(--g1) 100%);color:#fff;text-align:center}}
#endc .ok{{width:180px;height:180px;border-radius:90px;background:var(--yel);color:var(--ink);font-weight:800;font-size:120px;line-height:180px}}
#endc h1{{font-size:78px;line-height:1.08;margin:50px 0 0;letter-spacing:-1px}}
#endc p{{font-size:46px;font-weight:800;margin:40px 0 0;color:var(--yel)}}
#endc .ge{{margin-top:70px;display:flex;align-items:center;gap:18px;font-size:40px;font-weight:800}}
#endc .ge span{{width:84px;height:84px;border-radius:22px;background:#fff;display:flex;align-items:center;justify-content:center}}
</style></head>
<body>
<div id="root" data-composition-id="main" data-width="1080" data-height="1920" data-duration="{END}">
<div id="shadow"></div>
<video id="phone" class="clip" src="assets/phone.mp4" data-start="0" data-duration="{END}" data-track-index="0" muted playsinline></video>
<svg id="bezel" viewBox="0 0 {round(592*K)} {round(1280*K)}"><path fill-rule="evenodd" fill="#0A0C10" d="M56 -14 H{round(592*K)-56} A70 70 0 0 1 {round(592*K)+14} 56 V{round(1280*K)-56} A70 70 0 0 1 {round(592*K)-56} {round(1280*K)+14} H56 A70 70 0 0 1 -14 {round(1280*K)-56} V56 A70 70 0 0 1 56 -14Z M56 0 H{round(592*K)-56} Q{round(592*K)} 0 {round(592*K)} 56 V{round(1280*K)-56} Q{round(592*K)} {round(1280*K)} {round(592*K)-56} {round(1280*K)} H56 Q0 {round(1280*K)} 0 {round(1280*K)-56} V56 Q0 0 56 0Z"/></svg>
<div id="marks"></div>
<div id="plan" style="position:absolute;left:90px;width:900px;top:900px;z-index:7">
 <div class="pl" id="pl1"><b>1</b><div>{STR["pl1"]}<small>{STR["pl1s"]}</small></div></div>
 <div class="pl" id="pl2"><b>2</b><div>{STR["pl2"]}<small>{STR["pl2s"]}</small></div></div></div>
<div id="badge"><div>{STR["badge"]}<small>{STR["badges"]}</small></div></div>
<div id="top"></div>
<div id="caps" style="position:absolute;inset:0;z-index:12;pointer-events:none"></div>
<div id="endc"><div class="ok">✓</div><h1>{STR["end1"]}</h1><p>{STR["end2"]}</p><div class="ge"><svg viewBox="0 0 200 200" width="96" height="96" style="display:block;filter:drop-shadow(0 6px 14px rgba(0,0,0,.35))"><circle cx="100" cy="100" r="94" fill="#F5BD04" stroke="#151515" stroke-width="12"/><text x="100" y="111" text-anchor="middle" font-family="Onest" font-weight="800" font-size="94" letter-spacing="-5" fill="#151515">GO</text><text x="100" y="152" text-anchor="middle" font-family="Onest" font-weight="800" font-size="40" letter-spacing="-1.5" fill="#151515">Courier</text></svg>GO Courier</div></div>
<audio id="vo" src="assets/mix.wav" data-start="0" data-duration="{END}" data-track-index="10" data-volume="1"></audio>
</div>
<script>
window.__timelines=window.__timelines||{{}};
const tl=gsap.timeline({{paused:true}});
const M=document.getElementById('marks'), C=document.getElementById('caps');
const CAMEL=['#phone','#bezel','#shadow','#marks','#badge'];
CAMEL.forEach(id=>{{const e=document.querySelector(id); const r={{l:e.offsetLeft,t:e.offsetTop}}; gsap.set(e,{{transformOrigin:(540-r.l)+'px '+(960-r.t)+'px'}});}});
function cam(z,dy,t,d){{ if(d===0) gsap.set(CAMEL,{{scale:z,y:dy}}); else tl.to(CAMEL,{{scale:z,y:dy,duration:d,ease:'power2.inOut'}},t); }}
const ARROW='<svg viewBox="0 0 96 112" width="96" height="112"><defs><linearGradient id="ag" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE68A"/><stop offset="1" stop-color="#FFC21A"/></linearGradient></defs><path d="M37 6 H59 A7 7 0 0 1 66 13 V52 H80 A6 6 0 0 1 84.3 62.2 L52.3 97.2 A6 6 0 0 1 43.7 97.2 L11.7 62.2 A6 6 0 0 1 16 52 H30 V13 A7 7 0 0 1 37 6Z" fill="url(#ag)" stroke="#FFFFFF" stroke-width="5" stroke-linejoin="round"/></svg>';
function hl(i,x,y,w,h,t0,t1,tap,up){{
  const d=document.createElement('div'); d.className='hl'; d.style.cssText=`left:${{x-8}}px;top:${{y-8}}px;width:${{w+16}}px;height:${{h+16}}px`; M.appendChild(d);
  tl.fromTo(d,{{opacity:0,scale:1.15}},{{opacity:1,scale:1,duration:.3,ease:'back.out(2)'}},t0);
  tl.to(d,{{scale:1.04,duration:.45,yoyo:true,repeat:Math.max(0,Math.floor((t1-t0-.6)/.45)),ease:'sine.inOut'}},t0+.3);
  tl.to(d,{{opacity:0,duration:.2}},t1);
  if(tap){{
    const a=document.createElement('div'); a.className='ar'; a.innerHTML=ARROW; M.appendChild(a);
    const cx=x+w/2-48; const ay= up? y-120 : y+h+10;
    a.style.left=cx+'px'; a.style.top=ay+'px'; if(!up) a.style.transform='rotate(180deg)';
    const ta=Math.max(t0,t1-1.4);
    tl.fromTo(a,{{opacity:0,y:up?-40:40}},{{opacity:1,y:0,duration:.35,ease:'back.out(2)'}},ta);
    tl.to(a,{{y:up?14:-14,duration:.3,yoyo:true,repeat:1,ease:'sine.inOut'}},ta+.4);
    tl.to(a,{{opacity:0,duration:.15}},t1);
    const r=document.createElement('div'); r.className='rip'; r.style.left=(x+w/2)+'px'; r.style.top=(y+h/2)+'px'; M.appendChild(r);
    tl.fromTo(r,{{opacity:0,scale:1.35}},{{opacity:1,scale:.8,duration:.2,ease:'power2.out',immediateRender:false}},t1-.32); tl.to(r,{{opacity:0,scale:1.6,duration:.35,ease:'power2.out'}},t1-.1);
  }}
}}
function cap(i,a,b,part,txt,fs){{
  const d=document.createElement('div'); d.className='cap'; d.innerHTML=`<div class="part"><svg viewBox="0 0 200 200" width="40" height="40" style="vertical-align:-11px;margin-right:12px"><circle cx="100" cy="100" r="94" fill="#F5BD04" stroke="#151515" stroke-width="12"/><text x="100" y="111" text-anchor="middle" font-family="Onest" font-weight="800" font-size="94" letter-spacing="-5" fill="#151515">GO</text><text x="100" y="152" text-anchor="middle" font-family="Onest" font-weight="800" font-size="40" letter-spacing="-1.5" fill="#151515">Courier</text></svg>${{part}}</div><div class="txt" style="font-size:${{fs}}px">${{txt}}</div>`; C.appendChild(d);
  if(i===0) d.style.top='110px';
  tl.fromTo(d,{{opacity:0,y:24}},{{opacity:1,y:0,duration:.3,ease:'power2.out'}},a);
  tl.to(d,{{opacity:0,y:-12,duration:.2,ease:'power2.in'}},b);
}}
{chr(10).join(js)}
{chr(10).join(cam)}
tl.fromTo('#pl1',{{opacity:0,y:40}},{{opacity:1,y:0,duration:.4,ease:'back.out(2)'}},{T(4.7)});
tl.fromTo('#pl2',{{opacity:0,y:40}},{{opacity:1,y:0,duration:.4,ease:'back.out(2)'}},{T(7.3)});
tl.to(['#pl1','#pl2'],{{opacity:0,duration:.3}},{T(S['hook']['end']-.35)});
tl.fromTo('#badge',{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.4,ease:'back.out(2)'}},{T(badge_t0)});
tl.to('#badge',{{opacity:0,duration:.25}},{T(S['form']['start']+4.0)});
tl.fromTo('#endc',{{opacity:0}},{{opacity:1,duration:.4}},{T(ENDCARD)});
tl.from('#endc .ok',{{scale:0,duration:.45,ease:'back.out(2.5)'}},{T(ENDCARD+.1)});
tl.from(['#endc h1','#endc p','#endc .ge'],{{opacity:0,y:30,duration:.35,stagger:.15}},{T(ENDCARD+.25)});
tl.set({{}},{{}},{END});
window.__timelines['main']=tl;
</script></body></html>"""
HF.mkdir(exist_ok=True); (HF/"index.html").write_text(html)
print("END", END, "taps", [round(t,2) for t in taps])
print({k: round(v,2) for k, v in VO.items()})
