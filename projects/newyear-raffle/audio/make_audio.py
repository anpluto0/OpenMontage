"""python3 make_audio.py vo [ids…] | sfx | music   (из корня репо, PYTHONPATH=.)"""
import sys; B="projects/newyear-raffle/audio/"; sys.path.insert(0,B)
from tts_lib import *; from tts_lib import _tts; from concurrent.futures import ThreadPoolExecutor
C=json.load(open(B+"script.json")); L=C["lines"]
def vo(i):
    l=L[i]; v=C["voices"][l["who"]]; f=B+f"vo/{l['id']}.mp3"
    r=dict(text=l["text"],voice_id=v["id"],model_id="eleven_v4",language_code=v["lang"],stability=.3,similarity_boost=.8,seed=l.get("seed",11),with_timestamps=True,output_path=f)
    x=_tts.execute(r)
    if not x.success: return l["id"]+" FAIL "+str(x.error)
    d=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
    json.dump(x.data.get("word_timestamps"),open(f[:-3]+"words.json","w"),ensure_ascii=False)
    return f"{l['id']} {d:.2f}s "+" ".join(f"{w.get('word')}@{w.get('start'):.2f}" for w in (x.data.get("word_timestamps") or []))
SFX=[("crowd_loop","Large football stadium crowd ambience, steady excited cheering and murmur, wide stereo, no music, no speech",20),("goal_roar","Football stadium crowd erupts in a huge goal celebration roar, sudden explosion of cheering, no speech",6),
("whistle","Football referee whistle, one short sharp blast then a long one",2),("click","Single crisp heavy arcade button press click",1),("whoosh","Fast TV sports broadcast transition whoosh with sub hit",1.5),("drumroll","Tense snare drum roll building up, ends with cymbal hit",4),("bells","Bright magical sleigh bells shimmer, Christmas, short",2)]
def sfx(s):
    n,t,d=s; q=urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation",data=json.dumps(dict(text=t,duration_seconds=d,prompt_influence=.5)).encode(),headers={"xi-api-key":os.environ["ELEVENLABS_API_KEY"],"Content-Type":"application/json"})
    Path(B+f"sfx/{n}.mp3").write_bytes(urllib.request.urlopen(q,timeout=120).read()); return n+" ok"
m=sys.argv[1]
with ThreadPoolExecutor(3) as ex:
    if m=="vo": 
        ids=sys.argv[2:]
        for r in ex.map(vo,[i for i,l in enumerate(L) if not ids or l["id"] in ids]): print(r)
    if m=="sfx":
        for r in ex.map(sfx,SFX): print(r)
if m=="music":
    x=registry.get("music_gen").execute(dict(prompt="High-energy sports broadcast theme with festive New Year sparkle: punchy stadium drums, brass stabs, sleigh bells, driving 128 BPM, claps, triumphant and fun, instrumental background under commentators, consistent energy, no long intro",duration_seconds=75,force_instrumental=True,output_path=B+"music/bgm.mp3")); print("music",x.success,x.error)
