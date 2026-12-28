import sys; sys.path.insert(0, "projects/newyear-raffle/audio")
from tts_lib import *; from concurrent.futures import ThreadPoolExecutor
import numpy as np
D = "projects/newyear-raffle/audio/samples/"
RU = "[excited] Внимание... кнопка нажата! [shouting] Го-о-о-ол! Мырзагул! Алиев! Мухаметов! По десять тысяч тенге каждому!"
KZ = "[excited] Назар аударыңыз... батырма басылды! [shouting] Го-о-о-ол! Оразбаев! Мұханов! Воропаев! Әрқайсысына жиырма бес мың теңге!"
J = [("kz_adi","wbGUrCE6cHpRbU9idaMy","kk",KZ),("kz_yersultan","Wa1HorICOC58Tie62cWB","kk",KZ),("kz_bauyrzhan","vY2S8PHajlkrBS0F2Mpt","kk",KZ)]
def run(j):
    n,v,l,t = j; f = D+n+".mp3"; tts(t,v,l,f)
    raw = subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
    x = np.frombuffer(raw,np.int16).astype(float); f0=[]; e=[]
    for i in range(0,len(x)-1024,512):
        w=x[i:i+1024]; r=np.sqrt((w**2).mean()); e.append(r)
        if r<600: continue
        w=w-w.mean(); a=np.correlate(w,w,"full")[1023:]; k=40+int(np.argmax(a[40:230]))
        if a[k]>.45*a[0]: f0.append(16000/k)
    s = ""
    return f"{n}: {len(x)/16000:.1f}s f0 med {np.median(f0):.0f} p90 {np.percentile(f0,90):.0f} rms p90 {np.percentile(e,90):.0f} | {s}"
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(run,J): print(r)
