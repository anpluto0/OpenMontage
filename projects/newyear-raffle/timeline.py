"""Тайминг ролика из таймкодов озвучки → timeline.json"""
import json
from pathlib import Path
P=Path(__file__).parent; C=json.load(open(P/"audio/script.json")); TEMPO=1.1
W={l["id"]:[w for w in json.load(open(P/f"audio/vo2/{l['id']}.words.json")) if not w["word"].startswith("[")] for l in C["lines"]}
end=lambda i:W[i][-1]["end"]/TEMPO
at=lambda i,k:W[i][k]["start"]/TEMPO
S={}; t=.25
S["L01"]=t; t+=end("L01")+.12
S["L02"]=t; t+=end("L02")+.3
TAB=t-.15; S["L03"]=t; t+=end("L03")+.3
D1=t-.15; S["L04"]=t
P1=S["L04"]+end("L04")+.05                       # кнопка нажата (в записи 14.55)
S["L05"]=P1+1.62                                  # «Гол» — когда появляется первое имя (16.3)
t=S["L05"]+end("L05")+.35
D2=t-.15; S["L06"]=t
P2=S["L06"]+end("L06")-.1                         # нажатие в записи 10.95
S["L07"]=P2+1.3
t=S["L07"]+end("L07")+.4
BOARD=t-.2; S["L08"]=t; t+=end("L08")+.05
S["L09"]=t; t+=end("L09")+.75
R2=t-.2; S["L10"]=t; t+=end("L10")+.4
BG=t-.2; S["L11"]=t; t+=end("L11")+.75
FIN=t-.2; S["L12"]=t; END=round(t+end("L12")+1.7,2)
# сегменты экрана: (на экране с, до, источник, исх. с, исх. до, реальное время?)
SEG=[("A",TAB,TAB+3.6,.6,20.9,0),("A",TAB+3.6,D1,22.0,25.6,0),
 ("B",D1,P1-1.3,2.6,13.25,0),("B",P1-1.3,P1-1.3+8.45,13.25,21.7,1),("B",P1+7.15,D2,21.7,21.7,2),
 ("C",D2,P2-1.3,4.6,9.65,0),("C",P2-1.3,P2+5.4,9.65,16.3,1),("C",P2+5.4,BOARD+.5,16.3,16.3,2)]
out=dict(tempo=TEMPO,starts={k:round(v,3) for k,v in S.items()},TAB=TAB,D1=D1,P1=P1,D2=D2,P2=P2,BOARD=BOARD,R2=R2,BG=BG,FIN=FIN,END=END,seg=SEG,
 words={k:[dict(w=x["word"],s=round(S[k]+x["start"]/TEMPO,3),e=round(S[k]+x["end"]/TEMPO,3)) for x in v] for k,v in W.items()})
json.dump(out,open(P/"timeline.json","w"),ensure_ascii=False,indent=1)
print({k:round(v,2) for k,v in out.items() if isinstance(v,float)}); print(out["starts"])
