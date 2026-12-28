"""takes/ → vo2/Lxx.wav + words.json: реплики из единого диалога, фамилии из отобранных дублей, общий спектр и громкость у двух голосов."""
import json,subprocess,wave,numpy as np
from pathlib import Path
A=Path(__file__).parent; SR=44100; C=json.load(open(A/"script.json"))["lines"]
def load(n):
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(A/f"takes/{n}.mp3"),"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32).astype(float); return x,json.load(open(A/f"takes/{n}.json"))
def words(J,i=0):
    s=J["voice_segments"][i]; a=J["alignment"]; w=[];r=[]
    for q in range(s["character_start_index"],s["character_end_index"]+1):
        c=a["characters"][q] if q<s["character_end_index"] else " "
        if c.strip(): w.append(q)
        elif w:
            t="".join(a["characters"][z] for z in w).replace("\u0301","").replace("Тэзэкбаев","Тезекбаев")
            if not t.startswith("[") and t!="—": r.append([t,a["character_start_times_seconds"][w[0]],a["character_end_times_seconds"][w[-1]]])
            w=[]
    return r
dx,dj=load("dialogue"); NM={"L05":load("names_ru"),"L07":load("names_kz")}
def cut(x,b,e,fi=.012,fo=.09):
    y=x[max(0,int(b*SR)):int(e*SR)].copy(); n=int(fi*SR);m=int(fo*SR); y[:n]*=np.linspace(0,1,n); y[-m:]*=np.cos(np.linspace(0,np.pi/2,m))**2; return y
def piece(x,W,b0,e0):  # слова W в файле x; границы b0/e0 — пределы, дальше которых чужая речь
    b=max(b0,W[0][1]-.05); e=min(e0,W[-1][2]+.22); return cut(x,b,e),[[t,s-b,z-b] for t,s,z in W]
def join(ps,gap):
    out=np.zeros(0);W=[]
    for i,(y,w) in enumerate(ps):
        y=y*(10**(-20/20)/active(y)); o=len(out)/SR; W+=[[t,s+o,e+o] for t,s,e in w]; out=np.r_[out,y,np.zeros(int(gap*SR)) if i<len(ps)-1 else []]
    return out,W
def active(y): f=y[:len(y)//882*882].reshape(-1,882); r=np.sqrt((f**2).mean(1)); return np.sqrt((r[r>r.max()*.12]**2).mean())
L={}
for i,l in enumerate(C):
    s=dj["voice_segments"][i]; w=words(dj,i); b0,e0=s["start_time_seconds"],s["end_time_seconds"]
    if l["id"] in NM:
        k=3 if l["id"]=="L05" else 2; n=5 if l["id"]=="L05" else 6; nx,nj=NM[l["id"]]; nw=words(nj)
        L[l["id"]]=join([piece(dx,w[:k],b0,w[k][1]-.01),piece(nx,nw,0,len(nx)/SR),piece(dx,w[k+n:],w[k+n-1][2]+.01,e0)],.0)
    else: L[l["id"]]=join([piece(dx,w,b0,e0)],0)
FC=[100*2**(k/3) for k in range(22)]
def ltas(ys):
    n=4096;S=[];h=np.hanning(n)
    for y in ys:
        for i in range(0,len(y)-n,n//2):
            z=y[i:i+n]
            if np.sqrt((z**2).mean())>.02: S.append(np.abs(np.fft.rfft(z*h))**2)
    m=np.mean(S,0);f=np.fft.rfftfreq(n,1/SR); v=np.array([10*np.log10(m[(f>=c/1.122)&(f<c*1.122)].mean()+1e-12) for c in FC]); return v-v[5:16].mean()
who={l["id"]:l["who"] for l in C}; T={w:ltas([L[k][0] for k in L if who[k]==w]) for w in("RU","KZ")}; mid=(T["RU"]+T["KZ"])/2
print("до: Δ %.1f дБ"%np.sqrt(((T["RU"]-T["KZ"])**2).mean()))
def eq(y,g):
    N=len(y)+SR//4; F=np.fft.rfft(y,N); f=np.fft.rfftfreq(N,1/SR); G=np.interp(np.log(np.maximum(f,20)),np.log(FC),g); return np.fft.irfft(F*10**(G/20),N)[:len(y)]
R={}
for k,(y,w) in L.items():
    g=np.clip(mid-T[who[k]],-7,7); y=eq(y,g); y*=10**(-20/20)/active(y); R[k]=y
    with wave.open(str(A/f"vo2/{k}.wav"),"wb") as W: W.setnchannels(1);W.setsampwidth(2);W.setframerate(SR);W.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes())
    json.dump([dict(word=t,start=round(a,3),end=round(b,3)) for t,a,b in w],open(A/f"vo2/{k}.words.json","w"),ensure_ascii=False)
U={w:ltas([R[k] for k in R if who[k]==w]) for w in("RU","KZ")}; print("после: Δ %.1f дБ"%np.sqrt(((U["RU"]-U["KZ"])**2).mean()))
print({k:(round(len(R[k])/SR,2)," ".join(t for t,_,_ in L[k][1])) for k in("L05","L07")})
