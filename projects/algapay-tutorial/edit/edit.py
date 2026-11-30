#!/usr/bin/env python3
"""Монтаж записей экрана AlgaPay → phone.mp4 (592x1280, 30fps) + timeline.json.
Каждый сегмент: исходник, in/out, паузы (стоп-кадр) в начале/конце, зоны размытия (личные данные),
заплатки (кусок кадра из другого видео поверх, напр. сумма 500 000 вместо 750 000)."""
import json, subprocess, sys
from pathlib import Path
U = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
SRC = {"A": U/"d3927353-IMG_2068.MP4", "B": U/"5cd97d40-IMG_2069.MP4", "C": U/"19c2bb6d-IMG_2070.MP4"}
CO = (20, 66, 490, 104)            # строка компании + БИН
XF = 0.2                            # кроссфейд между сегментами
SEG = [
 dict(id="hook", s="C", a=0.0,   b=0.05, hs=0,   he=6.6, blur=[CO]),
 dict(id="prof", s="A", a=4.6,   b=5.95, hs=1.5, he=0,   blur=[CO], patch=("C", 0.5, (40, 296, 340, 76))),
 dict(id="acc",  s="A", a=9.6,   b=12.55,hs=0,   he=0,   blur=[(28,140,540,115),(28,268,540,262)]),
 dict(id="add",  s="A", a=18.7,  b=19.45,hs=0.6, he=0,   blur=[]),
 dict(id="card", s="A", a=19.5,  b=20.75,hs=0.7, he=0,   blur=[]),
 dict(id="form", s="A", a=40.0,  b=42.9, hs=0,   he=7.5, blur=[]),
 dict(id="kcode",s="B", a=12.5,  b=14.4, hs=0,   he=0,   blur=[(0,50,592,135),(250,410,120,58),(25,600,545,90),(0,780,592,75)]),
 dict(id="kok",  s="B", a=16.0,  b=17.85,hs=0.4, he=0,   blur=[(25,632,545,108),(250,440,120,52)]),
 dict(id="forte",s="B", a=31.0,  b=32.4, hs=0,   he=0,   blur=[(330,400,185,50)]),
 dict(id="upd",  s="B", a=40.6,  b=42.2, hs=0,   he=0,   blur=[(55,420,150,55),(55,915,150,55)]),
 dict(id="mine", s="B", a=46.0,  b=46.9, hs=0,   he=1.6, blur=[(20,272,310,85)]),
 dict(id="home", s="C", a=0.0,   b=0.75, hs=5.6, he=0,   blur=[CO]),
 dict(id="wd",   s="C", a=4.9,   b=7.65, hs=0.6, he=0,   blur=[(36,362,108,80),(148,400,130,36)]),
 dict(id="sign", s="C", a=17.95, b=18.55,hs=2.0, he=0,   blur=[(20,148,552,862)]),
 dict(id="sms",  s="C", a=20.9,  b=24.4, hs=0,   he=0,   blur=[(0,50,592,120),(40,222,512,74),(25,330,545,130),(140,785,240,70)]),
 dict(id="done", s="C", a=31.9,  b=35.6, hs=0,   he=5.8, blur=[(315,88,120,52)]),
]
def blurchain(boxes, lbl):
    if not boxes: return f"[{lbl}]null[o]", "o"
    parts, cur = [f"[{lbl}]split={len(boxes)+1}[base]" + "".join(f"[c{i}]" for i in range(len(boxes)))], "base"
    for i, (x, y, w, h) in enumerate(boxes):
        parts.append(f"[c{i}]crop={w}:{h}:{x}:{y},gblur=sigma=16:steps=3[b{i}]")
        parts.append(f"[{cur}][b{i}]overlay={x}:{y}[m{i}]"); cur = f"m{i}"
    return ";".join(parts), cur
tl, t = [], 0.0
files = []
for i, s in enumerate(SEG):
    f = OUT / f"seg_{i:02d}_{s['id']}.mp4"
    inp = ["-ss", str(s["a"]), "-t", str(round(s["b"]-s["a"], 3)), "-i", str(SRC[s["s"]])]
    fc = "[0:v]fps=30,scale=592:1280,setsar=1[v0]"
    lbl = "v0"
    if "patch" in s:
        ps, pt, (x, y, w, h) = s["patch"]
        inp += ["-ss", str(pt), "-i", str(SRC[ps])]
        fc += f";[1:v]scale=592:1280,crop={w}:{h}:{x}:{y},trim=end_frame=1,loop=-1:1:0,setpts=N/30/TB[pp];[v0][pp]overlay={x}:{y}:shortest=1[vp]"
        lbl = "vp"
    bc, o = blurchain(s["blur"], lbl)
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
