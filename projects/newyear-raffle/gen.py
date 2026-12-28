"""timeline.json + script.json → hyperframes/index.html"""
import json,random
from pathlib import Path
P=Path(__file__).parent; T=json.load(open(P/"timeline.json")); C=json.load(open(P/"audio/script.json")); D=T["END"]; W=T["words"]; ST=T["starts"]
BRAND="Green Express"; random.seed(5); J=lambda x:json.dumps(x,ensure_ascii=False)
A5=[("Мырзагул Ж.",72,"Еда",281),("Алиев М.",67,"Лавка",319),("Мухаметов К.",65,"Еда",345),("Саигов Е.",77,"Еда",236),("Абаев Д.",79,"Еда",214)]
B6=[("Оразбаев Т.",183,"Лавка",15),("Муханов М.",171,"Лавка",26),("Воропаев А.",131,"Еда",85),("Ташимов А.",173,"Еда",23),("Лес Б.",131,"Еда",88),("Тезекбаев К.",217,"Лавка",6)]
js=[]
# ---- субтитры: фразы до ~30 знаков, по таймкодам слов ----
n=0; NX={a["id"]:W[b["id"]][0]["s"]-.06 for a,b in zip(C["lines"],C["lines"][1:])}
for l in C["lines"]:
    ws=W[l["id"]]; ch=[]; cur=[]
    for w in ws:
        if w["w"]=="—": continue
        cur.append(w); tx=" ".join(x["w"] for x in cur)
        if w["w"][-1] in "!?.," and (len(tx)>13 or w["w"][-1] in "!?.") or len(tx)>27: ch.append(cur); cur=[]
    if cur: ch.append(cur)
    for i,c in enumerate(ch):
        tx=" ".join(x["w"] for x in c).replace("Го-о-о-ол!","ГО-О-О-ОЛ!"); a=c[0]["s"]-.05; b=ch[i+1][0]["s"]-.05 if i+1<len(ch) else min(c[-1]["e"]+.25,NX.get(l["id"],D))
        js.append(f"cap({n},{a:.3f},{b:.3f},{J(tx)},{J(l['tr'])},{J(l['who'])},{int(i==0)});"); n+=1
    js.append(f"talk({J(l['who'])},{J([[round(w['s'],3),round(w['e'],3)] for w in ws if w['w']!='—'])});")
g1,g2=ST["L05"],ST["L07"]
def names(line,rows,k,y0,x1):
    return [f"ring({W[line][i+1]['s']-.05:.3f},{W[line][i+1]['e']+.12:.3f},{110+34*k:.0f},{288+(290+122*i-y0)*k-44*k:.0f},{x1*k:.0f},{88*k:.0f});" for i in range(rows)]
js+=names("L05",5,860/740,6,300)+names("L07",6,860/850,4,300)
js+=[f"goal({g1:.3f},0);",f"goal({g2:.3f},1);",f"press({T['P1']:.3f},{110+296*860/592:.0f},{288+(444-4)*860/592:.0f});",f"press({T['P2']:.3f},{110+296*860/592:.0f},{288+(894-290)*860/592:.0f});"]
p1=next(w["s"] for w in W["L05"] if w["w"]=="десять"); p2=next(w["s"] for w in W["L07"] if w["w"]=="жиырма")
def conf(t,n,seed):
    r=random.Random(seed); return "".join(f"cf({t+r.random()*.35:.2f},{r.randint(0,1080)},{r.randint(-60,60)},{r.randint(-300,300)},{r.randint(1300,2000)},{r.uniform(1.8,3):.2f},{r.randint(200,900)},{r.randint(0,4)});" for _ in range(n))
js+=[conf(g1,60,1),conf(g2,60,2),conf(T["BOARD"]+.2,50,3),conf(T["FIN"]+.1,60,4)]
sb=[(0,"Новогодний розыгрыш","№1 · 21–27 декабря"),(T["TAB"],"Участники · Қатысушылар","таблица доставок за неделю"),(T["D1"],"50–124 доставки","485 курьеров → 5 победителей"),(T["D2"],"125+ доставок","107 курьеров → 6 победителей"),(T["BOARD"],"Победители · Жеңімпаздар","№ — строка в таблице участников"),(T["R2"],"Розыгрыш №2 · 2-ұтыс","уже идёт · басталды"),(T["BG"],"Байга · Бәйге","идёт параллельно"),(T["FIN"],"Новогодний розыгрыш","удачи на линии · сәттілік!")]
for i,(a,x,y) in enumerate(sb): js.append(f"sb({i},{a:.3f},{(sb[i+1][0] if i+1<len(sb) else D):.3f},{J(x)},{J(y)});")
tags=[(T["TAB"],T["D1"],"f","ускорено"),(T["D1"],T["P1"]-1.3,"f","ускорено"),(T["P1"]-1.3,T["P1"]+7.15,"r","реальное время · без склеек"),(T["D2"],T["P2"]-1.3,"f","ускорено"),(T["P2"]-1.3,T["P2"]+5.4,"r","реальное время · без склеек")]
for i,(a,b,k,x) in enumerate(tags): js.append(f"tag({i},{a:.3f},{b:.3f},{J(k)},{J(x)});")
def show(id,a,b): js.append(f"show('{id}',{a:.3f},{b:.3f});")
show("hook",-1,T["TAB"]); show("board",T["BOARD"],T["R2"]); show("r2",T["R2"],T["BG"]); show("bg",T["BG"],T["FIN"]); show("fin",T["FIN"],D+9)
w1=W["L01"]; pick=lambda ln,s:next(w["s"] for w in W[ln] if w["w"].startswith(s))
js+=[f"pop('#h1',.15);pulse('#h1',{pick('L01','Пятьсот'):.3f});",f"pop('#h2',.35);pulse('#h2',{pick('L01','одиннадцать'):.3f});",f"pop('#h3',{ST['L02']+.15:.3f});",
 f"win({T['TAB']:.3f},{T['BOARD']:.3f});",f"lt('#l1',{pick('L03','Четыреста'):.3f},{pick('L03','сто')-.05:.3f});",f"lt('#l2',{pick('L03','сто'):.3f},{T['D1']-.1:.3f});",
 f"lt('#z1',{g1+1.0:.3f},{T['D2']:.3f});",f"lt('#z2',{g2+1.0:.3f},{T['BOARD']:.3f});",f"lt('#ts1',{T['P1']+2.6:.3f},{T['D2']:.3f});",f"lt('#ts2',{T['P2']+2.3:.3f},{T['BOARD']:.3f});",
 f"pop('#pz1',{p1-.1:.3f});",f"pop('#pz2',{p2-.1:.3f});",
 f"stag('#board .wc',{T['BOARD']+.25:.3f},.09);",f"pop('#r2d',{pick('L10','третьего')-.1:.3f});",f"pop('#r2a',{pick('L10','пятидесяти')-.1:.3f});",f"pop('#r2b',{pick('L10','шестидесяти')-.2:.3f});",
 f"stag('#bg .pr',{pick('L11','Кім'):.3f},.16);",f"pulse('#pr1',{pick('L11','жүз'):.3f});"]
def wc(r,c): return f'<div class="wc {c}"><b>{r[0]}</b><i>№{r[3]} · {r[1]} доставок · {r[2]}</i></div>'.replace("131 доставок","131 доставка").replace("72 доставок","72 доставки").replace("183 доставок","183 доставки").replace("171 доставок","171 доставка").replace("173 доставок","173 доставки")
snow="".join(f'<circle class="sn" data-v="{random.randint(60,150)}" data-p="{random.random():.3f}" cx="{random.randint(0,1080)}" cy="0" r="{random.uniform(2,6):.1f}" fill="#fff" opacity="{random.uniform(.25,.7):.2f}"/>' for _ in range(70))
cols=["#1F7A44","#2A9155","#F2D64B","#E9F5EC","#17613A","#E8685C"]
crowd="".join(f'<g class="cr" data-k="{random.random():.2f}"><circle cx="{x+random.randint(-8,8)}" cy="{y}" r="24" fill="{random.choice(["#EFC79A","#D9A878","#B98357"])}"/><rect x="{x-30}" y="{y+18}" width="60" height="70" rx="26" fill="{random.choice(cols)}"/></g>' for y in (1130,1190,1250,1310,1370) for x in range(-10+(y//60%2)*32,1110,64))
html=f"""<!doctype html>
<html lang="ru"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/><title>Розыгрыш №1</title>
<script src="vendor/gsap.min.js"></script><script src="mascot_lib.js"></script>
<style>
@font-face{{font-family:Onest;font-weight:800;src:url(assets/onest-cyrillic-800-normal.woff2);unicode-range:U+0400-045F,U+2116}}
@font-face{{font-family:Onest;font-weight:800;src:url(assets/onest-cyrillic-ext-800-normal.woff2);unicode-range:U+0460-052F,U+20B8}}
@font-face{{font-family:Onest;font-weight:800;src:url(assets/onest-latin-800-normal.woff2);unicode-range:U+0000-00FF,U+2010-2027,U+2192,U+00B7}}
@font-face{{font-family:Onest;font-weight:500;src:url(assets/onest-cyrillic-400-normal.woff2);unicode-range:U+0400-045F,U+2116}}
@font-face{{font-family:Onest;font-weight:500;src:url(assets/onest-cyrillic-ext-400-normal.woff2);unicode-range:U+0460-052F,U+20B8}}
@font-face{{font-family:Onest;font-weight:500;src:url(assets/onest-latin-400-normal.woff2);unicode-range:U+0000-00FF,U+2010-2027,U+2192,U+00B7}}
:root{{--g:#1C6B3A;--dk:#0B2718;--yel:#FFD54A;--ink:#14161B;--red:#E5483C;--sky:#7CCBF2}}
html,body{{margin:0;background:var(--dk)}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Onest,sans-serif;font-weight:800;color:#fff;background:linear-gradient(#0B2718 0%,#134A2A 62%,#1C6B3A 100%)}}
.abs{{position:absolute}} svg{{display:block;overflow:visible}}
#beams{{left:0;top:0;z-index:0}} #crowd{{left:0;top:0;z-index:1}} #snow{{left:0;top:0;z-index:2}}
#phone{{position:absolute;left:110px;top:288px;width:860px;height:950px;z-index:3;opacity:0}}
#frame{{left:96px;top:274px;width:888px;height:978px;box-sizing:border-box;border:14px solid #F4F7F5;border-radius:30px;z-index:4;opacity:0;box-shadow:0 0 0 6px #0A1C12,0 20px 60px rgba(0,0,0,.5)}}
#ov{{left:0;top:0;width:1080px;height:1920px;z-index:5}}
.sb{{left:110px;top:150px;width:860px;height:104px;z-index:9;display:flex;align-items:center;background:#F4F7F5;color:var(--ink);border-radius:24px;overflow:hidden;opacity:0}}
.sb .m{{width:104px;height:104px;background:var(--g);display:flex;align-items:center;justify-content:center;flex:none}} .sb .m img{{width:72px;height:72px}}
.sb div.t{{padding-left:28px;font-size:44px;line-height:1.08;white-space:nowrap}} .sb small{{display:block;font-size:27px;font-weight:500;color:#3D4A42;margin-top:2px}}
.tag{{left:136px;top:1212px;height:46px;line-height:44px;padding:0 20px;border-radius:23px;font-size:27px;opacity:0;white-space:nowrap;background:rgba(20,22,27,.88)}}
.tag.r{{background:var(--red)}} .tag.r:before{{content:"";display:inline-block;width:16px;height:16px;border-radius:8px;background:#fff;margin-right:12px}}
.panel{{left:70px;top:288px;width:940px;height:950px;z-index:5;opacity:0;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center}}
.cap{{left:60px;top:1262px;width:960px;text-align:center;opacity:0;z-index:12}}
.cap .c{{display:inline-block;background:var(--ink);border-radius:26px;padding:12px 30px 16px;font-size:52px;line-height:1.12;max-width:900px;box-sizing:border-box}} .cap.RU .c{{color:var(--yel)}} .cap.KZ .c{{color:var(--sky)}}
.tr{{left:60px;top:1358px;width:960px;text-align:center;opacity:0;z-index:12}} .tr span{{display:inline-block;background:rgba(244,247,245,.94);color:var(--ink);font-weight:500;font-size:30px;line-height:1.2;padding:7px 22px 9px;border-radius:18px}}
.ring{{border:7px solid var(--yel);border-radius:26px;box-sizing:border-box;opacity:0;box-shadow:0 0 30px rgba(255,213,74,.6)}}
.lt{{opacity:0}}
.pz{{background:var(--yel);color:var(--ink);border-radius:30px;text-align:center;padding:22px 34px 26px;font-size:78px;line-height:1;white-space:nowrap}} .pz small{{display:block;font-size:32px;margin-top:10px}}
.goal{{z-index:7;font-size:176px;letter-spacing:-6px;line-height:1;color:var(--yel);opacity:0;white-space:nowrap;-webkit-text-stroke:26px var(--ink);paint-order:stroke fill}}
.rip{{width:150px;height:150px;margin:-75px 0 0 -75px;border-radius:75px;background:rgba(255,255,255,.35);border:6px solid #fff;box-sizing:border-box;opacity:0}}
#board{{flex-direction:row;gap:24px;align-items:stretch;z-index:6}} #board .col{{flex:1;display:flex;flex-direction:column;gap:14px}}
.hd{{background:var(--yel);color:var(--ink);border-radius:26px;padding:16px 10px 20px;font-size:58px;line-height:1;white-space:nowrap}} .hd small{{display:block;font-size:29px;margin-top:8px}}
.wc{{background:#F4F7F5;color:var(--ink);border-radius:22px;padding:14px 22px 16px;text-align:left}} .wc b{{display:block;font-size:44px;line-height:1.1;white-space:nowrap}} .wc i{{display:block;font-style:normal;font-weight:500;font-size:27px;line-height:1.22;color:#3D4A42;margin-top:3px}}
.big{{font-size:100px;line-height:1.02;letter-spacing:-2px}} .kz{{font-size:54px;color:var(--yel);margin-top:14px;line-height:1.1}}
.bx{{background:#F4F7F5;color:var(--ink);border-radius:34px;padding:26px 40px 32px;box-sizing:border-box}}
.row{{display:flex;gap:24px;width:100%}} .row>*{{flex:1}}
.pr{{display:flex;align-items:center;justify-content:space-between;background:#F4F7F5;color:var(--ink);border-radius:26px;padding:15px 34px 19px;width:100%;box-sizing:border-box;font-size:50px;margin-top:14px}} .pr b{{font-size:64px;white-space:nowrap}}
#desk{{left:0;top:1672px;width:1080px;height:248px;z-index:10;background:#F4F7F5;border-top:14px solid var(--yel);display:flex;justify-content:center}} #desk img{{height:58px;margin-top:38px}}
</style></head><body>
<div id="root" data-composition-id="main" data-width="1080" data-height="1920" data-duration="{D}">
<svg id="beams" class="abs" width="1080" height="1920"><g fill="#fff"><path class="bm" opacity=".07" d="M60 40 L-260 1300 H330Z"/><path class="bm" opacity=".06" d="M60 40 L330 1300 H820Z"/><path class="bm" opacity=".07" d="M1020 40 L760 1300 H1340Z"/><path class="bm" opacity=".06" d="M1020 40 L250 1300 H700Z"/></g><g fill="#F4F7F5"><rect x="14" y="20" width="92" height="44" rx="12"/><rect x="974" y="20" width="92" height="44" rx="12"/></g></svg>
<svg id="crowd" class="abs" width="1080" height="1920">{crowd}<rect y="1040" width="1080" height="400" fill="#0B2718" opacity=".5"/><rect y="1440" width="1080" height="480" fill="#2A9155"/><rect y="1440" width="1080" height="10" fill="#F4F7F5"/></svg>
<video id="phone" class="clip" src="assets/screen.mp4" data-start="{T['TAB']:.3f}" data-duration="{T['BOARD']+.4-T['TAB']:.3f}" data-track-index="0" muted playsinline></video>
<div id="frame" class="abs"></div>
<svg id="snow" class="abs" width="1080" height="1920">{snow}</svg>
<div id="ov" class="abs">
 <div id="l1" class="abs lt pz" style="left:150px;top:1000px">485 курьеров<small>50–124 доставки · 1-лига</small></div>
 <div id="l2" class="abs lt pz" style="left:150px;top:1000px">107 курьеров<small>125+ доставок · жоғарғы лига</small></div>
 <div id="ts1" class="abs lt ring" style="left:114px;top:405px;width:356px;height:45px;border-width:5px;border-radius:16px"></div>
 <div id="ts2" class="abs lt ring" style="left:114px;top:391px;width:312px;height:43px;border-width:5px;border-radius:16px"></div>
 <div id="z1" class="abs lt" style="left:490px;top:400px;font-size:31px;line-height:1.2">= 16:55:43 по Алматы</div>
 <div id="z2" class="abs lt" style="left:446px;top:386px;font-size:31px;line-height:1.2">= 16:57:36 по Алматы</div>
 <div id="pz1" class="abs pz" style="right:136px;top:860px;font-size:56px;opacity:0">10 000 ₸<small>каждому · әрқайсысына</small></div>
 <div id="pz2" class="abs pz" style="right:136px;top:860px;font-size:56px;opacity:0">25 000 ₸<small>каждому · әрқайсысына</small></div>
</div>
<div id="hook" class="abs panel"><div class="big">Новогодний<br>розыгрыш</div><div class="kz">Жаңажылдық ұтыс ойыны</div>
 <div class="row" style="margin-top:50px"><div class="bx" id="h1" style="opacity:0;font-size:130px;line-height:1">592<div style="font-size:40px">курьера</div></div><div class="bx" id="h2" style="opacity:0;background:var(--yel);font-size:130px;line-height:1">11<div style="font-size:40px">победителей</div></div></div>
 <div class="bx" id="h3" style="opacity:0;margin-top:24px;width:100%;font-size:62px;line-height:1.1">Призы недели: 200 000 ₸</div></div>
<div id="board" class="abs panel"><div class="col"><div class="hd">10 000 ₸<small>50–124 доставки</small></div>{''.join(wc(r,'a') for r in A5)}</div><div class="col"><div class="hd">25 000 ₸<small>125+ доставок</small></div>{''.join(wc(r,'b') for r in B6)}</div></div>
<div id="r2" class="abs panel"><div class="big">Розыгрыш №2<br>начался!</div><div class="kz">Екінші ұтыс басталды!</div>
 <div class="bx" id="r2d" style="opacity:0;margin-top:40px;width:100%;font-size:60px;line-height:1.1">28 декабря – 3 января<div style="font-weight:500;font-size:34px;margin-top:8px">итоги 4 января · қорытынды 4 қаңтарда</div></div>
 <div class="row" style="margin-top:24px"><div class="bx" id="r2a" style="opacity:0;font-size:38px;line-height:1.15">50–124 доставки<div style="font-size:58px;margin-top:10px;white-space:nowrap">5 × 15 000 ₸</div></div><div class="bx" id="r2b" style="opacity:0;background:var(--yel);font-size:38px;line-height:1.15">125+ доставок<div style="font-size:58px;margin-top:10px;white-space:nowrap">5 × 65 000 ₸</div></div></div></div>
<div id="bg" class="abs panel"><div class="big">Байга · Бәйге</div><div class="kz" style="font-size:44px">Больше всех доставок — забирай приз</div>
 <div style="width:100%;margin-top:26px"><div class="pr" id="pr1" style="background:var(--yel)">Еда · 1 место<b>150 000 ₸</b></div><div class="pr">Еда · 2 место<b>100 000 ₸</b></div><div class="pr">Еда · 3 место<b>70 000 ₸</b></div><div class="pr">Лавка · 1 место<b>80 000 ₸</b></div></div>
 <div style="font-weight:500;font-size:34px;margin-top:20px;background:var(--ink);border-radius:20px;padding:8px 26px 11px">21 декабря – 10 января · итоги 11 января</div></div>
<div id="fin" class="abs panel"><div class="big" style="font-size:112px">Алға,<br>курьерлер!</div><div class="bx" style="margin-top:50px;width:100%;font-size:62px;line-height:1.12">50 доставок за неделю —<br>и вы в игре</div><div class="kz" style="font-size:46px">Аптасына 50 жеткізу — сіз ойындасыз</div></div>
<svg class="abs" id="com" style="left:0;top:0;z-index:9" width="1080" height="1920"></svg>
<div id="desk" class="abs"><img src="assets/ge_wordmark.svg" alt="{BRAND}"/></div>
<svg class="abs" id="mics" style="left:0;top:0;z-index:11" width="1080" height="1920"></svg>
<div id="dyn"></div>
<audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{D}" data-track-index="10" data-volume="1"></audio>
</div>
<script>
window.__timelines=window.__timelines||{{}}; const tl=gsap.timeline({{paused:true}}), $=s=>document.querySelector(s), OV=$('#ov'), DY=$('#dyn');
const mk=(p,c,h,st)=>{{const e=document.createElement('div'); e.className='abs '+c; if(h)e.innerHTML=h; if(st)e.style.cssText=st; p.appendChild(e); return e;}};
// ---- комментаторы ----
PAL.sky=['#7CCBF2','#4F9DC6'];
const FC=['proud','smile','shock','happy'];
const hat=`<path d="M-176 -520 C-150 -690 40 -740 170 -650 C214 -620 236 -570 232 -540 C190 -590 150 -590 166 -520Z" fill="#E5483C"/><circle cx="236" cy="-528" r="36" fill="#fff"/><rect x="-196" y="-556" width="380" height="70" rx="35" fill="#fff"/>`;
const phones=`<path d="M-214 -400 C-214 -640 214 -640 214 -400" fill="none" stroke="#14161B" stroke-width="22"/><rect x="-246" y="-446" width="62" height="118" rx="28" fill="#14161B"/><rect x="184" y="-446" width="62" height="118" rx="28" fill="#14161B"/>`;
function who(id,col,x){{ $('#com').insertAdjacentHTML('beforeend',`<g id="${{id}}-p"><g transform="translate(${{x}} 1748) scale(.5)">${{mascot({{id,col,face:FC}})}}</g></g>`); $('#'+id+'-sq').insertAdjacentHTML('beforeend',phones+hat);
 const m=x<540?1:-1; $('#mics').insertAdjacentHTML('beforeend',`<path d="M${{x+m*150}} 1690 Q${{x+m*150}} 1652 ${{x+m*84}} 1646" stroke="#14161B" stroke-width="11" fill="none" stroke-linecap="round"/><rect x="${{x+m*66-24}}" y="1630" width="48" height="32" rx="16" fill="${{id==='ru'?'#FFD54A':'#7CCBF2'}}" stroke="#14161B" stroke-width="7"/>`); }}
who('ru','hero',250); who('kz','sky',830);
const face=(id,n,t)=>FC.forEach(f=>tl.set(`#${{id}}-f-${{f}}`,{{opacity:f===n?1:0}},t));
['ru','kz'].forEach(id=>FC.forEach(f=>gsap.set(`#${{id}}-f-${{f}}`,{{opacity:f==='smile'?1:0}})));
function talk(w,ws){{ const id=w.toLowerCase(), o=id==='ru'?'kz':'ru';
 ws.forEach(([a,b],i)=>{{ const d=b-a, n=Math.max(1,Math.round(d/.24)); for(let k=0;k<n;k++){{ face(id,'proud',a+k*d/n); face(id,'smile',a+(k+.62)*d/n); }} }});
 const a=ws[0][0], b=ws[ws.length-1][1]; tl.to('#'+id+'-sq',{{y:-26,duration:.19,yoyo:true,repeat:2*Math.max(1,Math.round((b-a)/.76))-1,ease:'sine.inOut'}},a);
 tl.to('#'+id+'-p',{{y:-14,duration:.2}},a); tl.to('#'+id+'-p',{{y:0,duration:.2}},b); tl.to('#'+o+'-sq',{{rotation:o==='ru'?4:-4,svgOrigin:'0 0',duration:.3}},a); tl.to('#'+o+'-sq',{{rotation:0,svgOrigin:'0 0',duration:.3}},b); }}
function cap(i,a,b,t,tr,w,first){{ const e=mk(DY,'cap '+w,`<div class="c">${{t}}</div>`); if(t.length>25) e.firstChild.style.fontSize='42px'; if(t.length>31) e.firstChild.style.fontSize='36px'; tl.set(e,{{opacity:1}},Math.max(0,a)); tl.fromTo(e,{{scale:.9}},{{scale:1,duration:.14,ease:'back.out(2)',immediateRender:false}},Math.max(0,a)); tl.set(e,{{opacity:0}},b);
 if(first){{ const l=TR[w+tr]; const r=mk(DY,'tr',`<span>${{tr}}</span>`); tl.set(r,{{opacity:1}},Math.max(0,a)); tl.set(r,{{opacity:0}},l); }} }}
const TR={J({l['who']+l['tr']:round(min(W[l['id']][-1]['e']+.25,NX.get(l['id'],D)),3) for l in C['lines']})};
// ---- графика ----
function sb(i,a,b,x,y){{ const e=mk(DY,'sb',`<div class="m"><img src="assets/ge_mark.svg"/></div><div class="t">${{x}}<small>${{y}}</small></div>`); if(i===0) gsap.set(e,{{opacity:1}}); else {{ tl.set(e,{{opacity:1}},a); tl.fromTo(e,{{rotationX:-80}},{{rotationX:0,duration:.35,ease:'back.out(1.6)',immediateRender:false}},a); }} tl.set(e,{{opacity:0}},b); }}
function tag(i,a,b,k,x){{ const e=mk(OV,'tag '+k,x); tl.to(e,{{opacity:1,duration:.15}},a+.2); tl.to(e,{{opacity:0,duration:.1}},b); }}
function show(id,a,b){{ const e='#'+id; if(a<0) gsap.set(e,{{opacity:1}}); else tl.fromTo(e,{{opacity:0,scale:.92}},{{opacity:1,scale:1,duration:.3,ease:'power3.out'}},a); tl.to(e,{{opacity:0,duration:.2}},b-.2); }}
const pop=(s,t)=>tl.fromTo(s,{{opacity:0,scale:.5}},{{opacity:1,scale:1,duration:.35,ease:'back.out(2)'}},t), pulse=(s,t)=>tl.to(s,{{scale:1.05,duration:.18,yoyo:true,repeat:5,ease:'sine.inOut'}},t);
const stag=(s,t,d)=>tl.fromTo(s,{{opacity:0,y:40}},{{opacity:1,y:0,duration:.3,ease:'back.out(1.6)',stagger:d}},t);
function win(a,b){{ tl.to(['#phone','#frame'],{{opacity:1,duration:.25}},a); tl.to(['#phone','#frame'],{{opacity:0,duration:.2}},b-.1); tl.to(['#pz1','#z1','#ts1'],{{opacity:0,duration:.15}},{T['D2']-.2:.3f}); tl.to(['#pz2','#z2','#ts2'],{{opacity:0,duration:.15}},b-.15); }}
function lt(s,a,b){{ tl.fromTo(s,{{opacity:0,x:-40}},{{opacity:1,x:0,duration:.25,ease:'power3.out'}},a); tl.to(s,{{opacity:0,duration:.15}},b-.15); }}
function ring(a,b,x,y,w,h){{ const e=mk(OV,'ring','',`left:${{x}}px;top:${{y}}px;width:${{w}}px;height:${{h}}px`); tl.fromTo(e,{{opacity:0,scale:1.25}},{{opacity:1,scale:1,duration:.18,ease:'back.out(2)'}},a); tl.to(e,{{opacity:.45,duration:.15}},b); tl.to(e,{{opacity:0,duration:.15}},a<{T['D2']}?{T['D2']-.2:.3f}:{T['BOARD']-.15:.3f}); }}
function press(t,x,y){{ const e=mk(OV,'rip','',`left:${{x}}px;top:${{y}}px`); tl.fromTo(e,{{opacity:0,scale:1.6}},{{opacity:1,scale:.8,duration:.25,immediateRender:false}},t-.25); tl.to(e,{{opacity:0,scale:2,duration:.4}},t);
 ['ru','kz'].forEach(id=>{{ for(let k=0;k<6;k++) face(id,'shock',t+.35+k*.001); }}); }}
function goal(t,n){{ const e=mk(DY,'goal','ГОООЛ!','left:225px;top:1010px'); tl.fromTo(e,{{opacity:0,scale:.3,rotation:-14}},{{opacity:1,scale:1,rotation:-7,duration:.28,ease:'back.out(2.2)'}},t); tl.to(e,{{opacity:0,scale:1.25,duration:.2}},t+.85);
 const o=n?'ru':'kz'; face(o,'happy',t); tl.to('#'+o+'-p',{{y:-70,duration:.22,yoyo:true,repeat:9,ease:'power2.out'}},t);
 ['ru','kz'].forEach(id=>{{ tl.to('#'+id+'-armL',{{rotation:120,svgOrigin:'-190 -300',duration:.2}},t); tl.to('#'+id+'-armR',{{rotation:-120,svgOrigin:'190 -300',duration:.2}},t); tl.to(['#'+id+'-armL','#'+id+'-armR'],{{rotation:0,duration:.3}},t+2.6); }});
 tl.to('.cr',{{y:-34,duration:.2,yoyo:true,repeat:13,ease:'sine.inOut',stagger:{{each:.004,from:'random'}}}},t); }}
const CF=['#FFD54A','#E5483C','#fff','#7CCBF2','#2A9155'];
function cf(t,x,y,dx,dy,d,r,c){{ const e=mk(DY,'','',`left:${{x}}px;top:${{y-80}}px;width:18px;height:28px;background:${{CF[c]}};border-radius:4px;opacity:0;z-index:2`); tl.set(e,{{opacity:1}},t); tl.to(e,{{x:dx,y:dy,rotation:r,duration:d,ease:'none'}},t); tl.set(e,{{opacity:0}},t+d); }}
document.querySelectorAll('.sn').forEach(c=>{{ const v=+c.dataset.v,p=+c.dataset.p*1960; tl.fromTo(c,{{y:p-20}},{{y:p-20+v*{D},duration:{D},ease:'none',modifiers:{{y:y=>(parseFloat(y)%1960)+'px'}}}},0); }});
document.querySelectorAll('.cr').forEach((g,i)=>{{ if(i%3===0) tl.to(g,{{y:-8,duration:.34+ +g.dataset.k*.2,yoyo:true,repeat:Math.floor({D}/.6),ease:'sine.inOut'}},+g.dataset.k*.3); }});
tl.to('.bm',{{rotation:4,svgOrigin:'540 40',duration:3.2,yoyo:true,repeat:{int(D/3.2)},ease:'sine.inOut',stagger:.5}},0);
{chr(10).join(js)}
face('ru','happy',{T['BOARD']+.0:.3f}); face('kz','happy',{T['BOARD']:.3f});
tl.set({{}},{{}},{D}); window.__timelines['main']=tl;
</script></body></html>"""
(P/"hyperframes/index.html").write_text(html); print("ok",n,"caps",D)
