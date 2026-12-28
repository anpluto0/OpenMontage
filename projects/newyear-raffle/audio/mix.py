"""Сведение: голос (панорама, компрессия), толпа, эффекты, музыка с дакингом → hyperframes/assets/mix.wav, −14 LUFS"""
import json,subprocess,sys
from pathlib import Path
A=Path(__file__).parent; T=json.load(open(A.parent/"timeline.json")); C=json.load(open(A/"script.json")); D=T["END"]; inp=[];f=[]
def add(p): inp.extend(["-i",str(p)]); return len(inp)//2-1
F="aformat=sample_rates=48000:channel_layouts=stereo"
vo=[]
for l in C["lines"]:
    i=add(A/f"vo/{l['id']}.mp3"); L,R=(1,.72) if l["who"]=="RU" else (.72,1); e=T["words"][l["id"]][-1]["e"]-T["starts"][l["id"]]+.4
    f.append(f"[{i}:a]atempo={T['tempo']},highpass=f=90,loudnorm=I=-16:TP=-2:LRA=7,acompressor=threshold=-18dB:ratio=3:attack=5:release=120,{F},atrim=0:{e:.3f},afade=t=in:d=0.02,afade=t=out:st={e-.25:.3f}:d=0.25,aecho=0.9:0.6:55:0.07,pan=stereo|c0={L}*c0|c1={R}*c1,adelay={int(T['starts'][l['id']]*1000)}:all=1[v{l['id']}]"); vo.append(f"[v{l['id']}]")
f.append("".join(vo)+f"amix=inputs={len(vo)}:normalize=0,apad=whole_dur={D},atrim=0:{D},volume=3dB,asplit=4[vo0][k1][k2][k3]")
g1,g2=T["starts"]["L05"],T["starts"]["L07"]; w=T["words"]["L10"][2]["s"]
fx=[("whistle",0,-22,0,2),("whoosh",T["TAB"]-.25,-29,0,1.5),("whoosh",T["D1"]-.2,-30,0,1.5),("click",T["P1"]-.05,-4,0,1),("drumroll",g1-1.75,-19,2.2,4.05),("goal_roar",g1-.1,-13,0,6),("whoosh",T["D2"]-.2,-30,0,1.5),("click",T["P2"]-.05,-4,0,1),("drumroll",g2-1.55,-19,2.4,4.05),("goal_roar",g2-.1,-13,0,6),("whoosh",T["BOARD"]-.2,-30,0,1.5),("bells",T["BOARD"]+.2,-6,0,2),("goal_roar",T["BOARD"],-19,0,6),("whoosh",T["R2"]-.2,-30,0,1.5),("whistle",w-.1,-22,0,1.2),("whoosh",T["BG"]-.2,-30,0,1.5),("goal_roar",T["FIN"],-17,0,6),("bells",T["FIN"]+.3,-6,0,2)]
s=[]
for n,(x,at,g,a,b) in enumerate(fx):
    i=add(A/f"sfx/{x}.mp3"); d=b-a; f.append(f"[{i}:a]{F},atrim={a}:{b},asetpts=N/SR/TB,volume={g}dB,afade=t=in:d=0.02,afade=t=out:st={max(0,d-min(.8,d*.4)):.2f}:d={min(.8,d*.4):.2f},adelay={int(max(0,at)*1000)}:all=1[s{n}]"); s.append(f"[s{n}]")
f.append("".join(s)+f"amix=inputs={len(s)}:normalize=0,apad=whole_dur={D},atrim=0:{D}[fx0]"); f.append("[fx0][k3]sidechaincompress=threshold=0.04:ratio=3.5:attack=60:release=350[fx]")
i=add(A/"sfx/crowd_loop.mp3"); f.append(f"[{i}:a]{F},aloop=loop=-1:size=900000,atrim=0:{D},volume=-23dB[cr]"); f.append("[cr][k1]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=400[crd]")
i=add(A/"music/bgm.mp3"); dip="+".join(f"between(t,{p-.1:.2f},{g-.05:.2f})" for p,g in ((T["P1"],g1),(T["P2"],g2)))
f.append(f"[{i}:a]{F},atrim=0:{D},volume=-20dB,volume='if({dip},0.12,1)':eval=frame,afade=t=out:st={D-1.6}:d=1.6[mu]"); f.append("[mu][k2]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=300[mud]")
f.append("[vo0]volume=6dB[vo]")
m=sys.argv[1] if len(sys.argv)>1 else "mix"
SOLO={"mix":"[vo][fx][crd][mud]amix=inputs=4:normalize=0,","vo":"[fx]anullsink;[crd]anullsink;[mud]anullsink;[vo]","bed":"[vo]anullsink;[fx][crd][mud]amix=inputs=3:normalize=0,"}[m]
f.append(f"{SOLO}volume=5.4dB,alimiter=limit=0.79:level=0,aresample=48000,atrim=0:{D},afade=t=out:st={D-.5}:d=0.5[o]")
out=Path(sys.argv[2]) if m!="mix" else A/"mix.wav"
subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*inp,"-filter_complex",";".join(f),"-map","[o]","-c:a","pcm_s16le",str(out)],check=True); print("mix ok",D)
