"""Единый диалог двух ведущих одним запросом v4 (одно «помещение»). python3 dialogue.py <out-prefix> <RU voice> <KZ voice> <seed> [stability]"""
import sys,json,os,base64,urllib.request,urllib.error
B="projects/newyear-raffle/audio/"; C=json.load(open(B+"script.json"))["lines"]
o,ru,kz,seed=sys.argv[1:5]; st=float(sys.argv[5]) if len(sys.argv)>5 else .4
body=dict(model_id="eleven_v4",seed=int(seed),settings=dict(stability=st,similarity=.8),inputs=[dict(text=l.get("say",l["text"]),voice_id=ru if l["who"]=="RU" else kz) for l in C])
q=urllib.request.Request("https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps?output_format=mp3_44100_192",data=json.dumps(body).encode(),headers={"xi-api-key":os.environ["ELEVENLABS_API_KEY"],"Content-Type":"application/json"})
try: r=json.load(urllib.request.urlopen(q,timeout=240))
except urllib.error.HTTPError as e: sys.exit(f"{e.code} "+e.read().decode()[:300])
open(o+".mp3","wb").write(base64.b64decode(r.pop("audio_base64"))); json.dump(r,open(o+".json","w"),ensure_ascii=False)
print(o.split("/")[-1],list(r),[(s.get("dialogue_input_index"),round(s["start_time_seconds"],1),round(s["end_time_seconds"],1)) for s in r.get("voice_segments",[])])
