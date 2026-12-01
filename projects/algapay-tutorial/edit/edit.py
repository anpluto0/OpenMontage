#!/usr/bin/env python3
"""Монтаж записей экрана AlgaPay → phone.mp4 (592x1280, 30fps) + timeline.json.
Каждый сегмент: исходник, in/out, паузы (стоп-кадр) в начале/конце, зоны размытия (личные данные),
заплатки (кусок кадра из другого видео поверх, напр. сумма 500 000 вместо 750 000)."""
import json, subprocess, sys
from pathlib import Path
U = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
OVR = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}   # {"id": {"hs":..,"he":..}} — паузы под другую озвучку
SRC = {"A": U/"d3927353-IMG_2068.MP4", "B": U/"5cd97d40-IMG_2069.MP4", "C": U/"19c2bb6d-IMG_2070.MP4"}
CO = (20, 66, 490, 104)            # строка компании + БИН
XF = 0.3                            # кроссфейд между сегментами
SEG = [   # blur: (x,y,w,h[,t0,t1]) — t0/t1 в секундах от начала сегмента (до пауз)
 dict(id="hook", s="C", a=0.0,   b=0.05, hs=0,   he=10.6, blur=[CO]),
 dict(id="prof", s="A", a=4.6,   b=6.3,  hs=1.5, he=0,   blur=[CO+(0,1.38)], patch=("C", 0.5, (40, 296, 340, 76), 0, 1.35)),
 dict(id="acc",  s="A", a=9.4,   b=13.3, hs=0,   he=0,   blur=[(28,140,540,115,0,3.25),(28,268,540,262,0,3.25)]),
 dict(id="add",  s="A", a=18.6,  b=19.6, hs=0.6, he=0,   blur=[]),
 dict(id="card", s="A", a=19.6,  b=21.0, hs=0.7, he=0,   blur=[]),
 dict(id="form", s="A", a=39.7,  b=43.0, hs=0,   he=4.6, blur=[]),
 dict(id="kaspi",s="B", a=15.2,  b=17.95,hs=1.5, he=0,   blur=[(0,0,592,190,0,0.95,"clean",1.4),(25,632,545,108,0,9,"freeze",1.0),(250,440,120,52,0,9,"freeze",1.0)]),
 dict(id="forte",s="B", a=30.8,  b=32.6, hs=0,   he=0,   blur=[(330,400,185,50)]),
 dict(id="upd",  s="B", a=40.4,  b=42.3, hs=0,   he=0,   blur=[(55,420,150,55),(55,915,150,55)]),
 dict(id="mine", s="B", a=45.9,  b=47.0, hs=0,   he=1.6, blur=[(20,272,310,85)]),
 dict(id="home", s="C", a=0.0,   b=0.8,  hs=5.6, he=0,   blur=[CO]),
 dict(id="wd",   s="C", a=4.8,   b=7.8,  hs=0.6, he=0,   blur=[(36,362,108,80),(148,400,130,36)]),
 dict(id="sign", s="C", a=17.9,  b=24.4, hs=2.0, he=0,   blur=[(20,148,552,862,0,1.15),(0,0,592,180,1.0,9,"clean",3.6),
                                                         (40,222,512,74,0.9,9,"freeze",3.6),(25,330,545,130,0.9,9,"freeze",3.6),(140,785,240,70,0.9,9,"freeze",3.6)]),
 dict(id="done", s="C", a=31.8,  b=35.6, hs=0,   he=5.8, blur=[(300,80,160,66,0,1.95,"freeze",0.05),(0,30,592,150,1.9,2.9,"clean",3.2)]),
]
def blurchain(boxes, lbl, src, a):
    """Возвращает (входы, граф). live — размытие по живому видео; freeze/clean — неподвижная заплатка из кадра ft."""
    extra, parts, cur = [], [], lbl
    live = [b for b in boxes if len(b) < 7 or b[6] == "live"]
    if live:
        parts.append(f"[{lbl}]split={len(live)+1}[base]" + "".join(f"[c{i}]" for i in range(len(live)))); cur = "base"
        for i, bx in enumerate(live):
            x, y, w, h = bx[:4]; en = f":enable='between(t,{bx[4]},{bx[5]})'" if len(bx) > 4 else ""
            parts.append(f"[c{i}]crop={w}:{h}:{x}:{y},gblur=sigma=16:steps=3[b{i}]")
            parts.append(f"[{cur}][b{i}]overlay={x}:{y}{en}[m{i}]"); cur = f"m{i}"
    for j, bx in enumerate([b for b in boxes if len(b) >= 7 and b[6] != "live"]):
        x, y, w, h, t0, t1, mode, ft = bx
        extra += ["-ss", str(a + ft), "-i", str(src)]
        k = 2 + j   # входы: 0 — сегмент, 1 — заплатка суммы (или пусто), 2+ — стоп-кадры
        fl = ",gblur=sigma=16:steps=3" if mode == "freeze" else ""
        parts.append(f"[{k}:v]scale=592:1280,trim=end_frame=1,crop={w}:{h}:{x}:{y}{fl},loop=-1:1:0,setpts=N/30/TB[f{j}]")
        parts.append(f"[{cur}][f{j}]overlay={x}:{y}:shortest=1:enable='between(t,{t0},{t1})'[n{j}]"); cur = f"n{j}"
    if not parts: parts.append(f"[{lbl}]null[o]"); cur = "o"
    return extra, ";".join(parts), cur
for _s in SEG: _s.update(OVR.get(_s["id"], {}))
tl, t = [], 0.0
files = []
for i, s in enumerate(SEG):
    f = OUT / f"seg_{i:02d}_{s['id']}.mp4"
    inp = ["-ss", str(s["a"]), "-t", str(round(s["b"]-s["a"], 3)), "-i", str(SRC[s["s"]])]
    fc = "[0:v]fps=30,scale=592:1280,setsar=1[v0]"
    lbl = "v0"
    if "patch" in s:
        ps, pt, (x, y, w, h), p0, p1 = s["patch"]
        inp += ["-ss", str(pt), "-i", str(SRC[ps])]
        fc += f";[1:v]scale=592:1280,crop={w}:{h}:{x}:{y},trim=end_frame=1,loop=-1:1:0,setpts=N/30/TB[pp];[v0][pp]overlay={x}:{y}:shortest=1:enable='between(t,{p0},{p1})'[vp]"
        lbl = "vp"
    else:
        inp += ["-f", "lavfi", "-i", "nullsrc=s=16x16:d=0.1"]
    extra, bc, o = blurchain(s["blur"], lbl, SRC[s["s"]], s["a"])
    inp += extra
    fc += ";" + bc + f";[{o}]tpad=start_mode=clone:start_duration={s['hs']}:stop_mode=clone:stop_duration={s['he']},format=yuv420p[out]"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *inp, "-filter_complex", fc, "-map", "[out]", "-an",
                    "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-r", "30", str(f)], check=True)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout)
    start = t if i == 0 else t - XF
    tl.append(dict(id=s["id"], start=round(start, 3), dur=round(d, 3), end=round(start + d, 3), hold_start=s["hs"], hold_end=s["he"]))
    t = start + d; files.append(f)
# xfade chain
args, fc, prev, off = [], [], "0:v", 0.0
for f in files: args += ["-i", str(f)]
for i in range(1, len(files)):
    off = tl[i]["start"]
    fc.append(f"[{prev}][{i}:v]xfade=transition=fade:duration={XF}:offset={off}[x{i}]"); prev = f"x{i}"
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *args, "-filter_complex", ";".join(fc), "-map", f"[{prev}]",
                "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "30", str(OUT/"phone.mp4")], check=True)
json.dump(dict(total=round(t, 3), segments=tl), open(OUT/"timeline.json", "w"), indent=1, ensure_ascii=False)
print("total", round(t, 2))
for s in tl: print(s)
