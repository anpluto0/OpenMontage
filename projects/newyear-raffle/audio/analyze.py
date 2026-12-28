"""Сходство «микрофонов» двух ведущих (спектр, фон, тон) + распознавание + ударный слог в фамилиях. analyze.py <prefix…>"""
import sys,json,subprocess,numpy as np,sherpa_onnx,glob
M=glob.glob("/tmp/claude-0/s/161923746159/scratchpad/asr/sherpa-onnx-nemo*")[0]+"/"
f=lambda p:glob.glob(M+p)[0]
R=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f("encoder*"),decoder=f("decoder*"),joiner=f("joiner*"),tokens=M+"tokens.txt",num_threads=4,model_type="nemo_transducer")
C=json.load(open("projects/newyear-raffle/audio/script.json"))["lines"]; SR=44100
def load(p,sr): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout,np.float32)
def ltas(x):
    n=4096; w=np.hanning(n); S=[]; 
    for i in range(0,len(x)-n,n//2):
        s=x[i:i+n]
        if np.sqrt((s**2).mean())>.01: S.append(np.abs(np.fft.rfft(s*w))**2)
    m=np.mean(S,0); fr=np.fft.rfftfreq(n,1/SR); c=[125*2**(k/3) for k in range(22)]; v=np.array([10*np.log10(m[(fr>=a/1.122)&(fr<a*1.122)].mean()+1e-12) for a in c]); return v-v[4:14].mean()
def f0(x):
    y=x[::4]; sr=SR//4; o=[]
    for i in range(0,len(y)-700,350):
        s=y[i:i+700]-y[i:i+700].mean()
        if np.sqrt((s**2).mean())<.03: continue
        a=np.correlate(s,s,"full")[699:]; k=26+int(np.argmax(a[26:140])); 
        if a[k]>.45*a[0]: o.append(sr/k)
    return np.median(o)
for p in sys.argv[1:]:
    J=json.load(open(p+".json")); x=load(p+".mp3",SR); y=load(p+".mp3",16000); G={"RU":[],"KZ":[]}; print("==",p.split("/")[-1])
    A=J["alignment"]; ch=A["characters"]; a0=A["character_start_times_seconds"]; a1=A["character_end_times_seconds"]
    for s in J["voice_segments"]:
        i=s["dialogue_input_index"]; l=C[i]; b,e=s["start_time_seconds"],s["end_time_seconds"]; seg=x[int(b*SR):int(e*SR)]; G[l["who"]].append(seg)
        st=R.create_stream(); st.accept_waveform(16000,y[int(b*16000):int(e*16000)]); R.decode_stream(st); print(" ",l["id"],l["who"],"%.0fdB"%(20*np.log10(np.sqrt((seg**2).mean()))),st.result.text)
        if l["id"] in("L05","L07"):
            i0,i1=s["character_start_index"],s["character_end_index"]; w=[];out=[]
            for q in range(i0,i1+1):
                c=ch[q] if q<i1 else " "
                if c.isalpha() or c=="\u0301": w.append(q)
                elif w:
                    t="".join(ch[z] for z in w)
                    if len(w)>2 and t[0].isupper():
                        V=[]
                        for z in w:
                            if ch[z].lower() in "аеёиоуыэюяәіөұү":
                                g=x[int(a0[z]*SR):int(max(a1[z],a0[z]+.03)*SR)]; V.append((ch[z],round(float((g**2).sum())/SR*1000,2),round(a1[z]-a0[z],2)))
                        if V: k=max(range(len(V)),key=lambda u:V[u][1]); out.append(t+"→"+"".join(v[0].upper() if u==k else v[0] for u,v in enumerate(V)))
                    w=[]
            print("     ударение по энергии:",*out)
    a,b=np.concatenate(G["RU"]),np.concatenate(G["KZ"]); d=ltas(a)-ltas(b); print("  спектр Δ rms %.1f dB (низ %.1f, верх %.1f) | тон RU %.0f KZ %.0f | уровень %.1f %.1f"%(np.sqrt((d**2).mean()),d[:4].mean(),d[15:].mean(),f0(a),f0(b),20*np.log10(a.std()),20*np.log10(b.std())))
