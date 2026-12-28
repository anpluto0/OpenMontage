"""Рендер окна-табло (860x950): исходные записи экрана → screen.mp4 с наездами камеры. Содержимое записей не меняется."""
import json,subprocess,sys,numpy as np
from pathlib import Path
from PIL import Image
P=Path(__file__).parent.parent; U=Path(sys.argv[1]); T=json.load(open(P/"timeline.json")); FPS=30; W,H=860,950; w0,h0=592,1280
SRC={"A":"7992f291-IMG_2245.MP4","B":"43e8c9e7-IMG_2246.MP4","C":"80469f13-IMG_2249.MP4"}
V={k:np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",str(U/f),"-vf",f"fps={FPS},scale={w0}:{h0}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout,np.uint8).reshape(-1,h0,w0,3) for k,f in SRC.items()}
# камера: источник → [(исх. время, x, y, ширина)] ; высота = ширина*H/W
CAM={"A":[(0,0,196,592)],"B":[(0,0,58,592),(15.8,0,58,592),(16.15,0,204,660)],"C":[(0,0,58,592),(9.0,0,58,592),(9.6,0,290,592),(11.75,0,290,592),(12.05,0,212,676)]}
def cam(k,t):
    c=CAM[k]
    if t<=c[0][0]: return c[0][1:]
    for a,b in zip(c,c[1:]):
        if t<=b[0]:
            u=(t-a[0])/(b[0]-a[0]); u=u*u*(3-2*u); return tuple(p+(q-p)*u for p,q in zip(a[1:],b[1:]))
    return c[-1][1:]
t0=T["TAB"]; t1=T["seg"][-1][2]; N=int(round((t1-t0)*FPS))
ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-crf","15","-preset","fast","-pix_fmt","yuv420p","-g","30",str(P/"hyperframes/assets/screen.mp4")],stdin=subprocess.PIPE)
for n in range(N):
    t=t0+n/FPS; s=[x for x in T["seg"] if x[1]-1e-6<=t] ; s=s[-1]
    u=(t-s[1])/max(1e-6,s[2]-s[1]); ts=s[3]+(s[4]-s[3])*min(1,max(0,u)); v=V[s[0]]; f=v[min(len(v)-1,int(ts*FPS))]
    x,y,w=cam(s[0],ts); h=w*H/W
    if x+w>w0: f=np.concatenate([f,np.tile(np.median(f[100:700,560:590].reshape(-1,3),0).astype(np.uint8),(h0,int(x+w-w0)+2,1))],1)
    ff.stdin.write(Image.fromarray(f).resize((W,H),Image.LANCZOS,box=(x,y,x+w,min(h0,y+h))).tobytes())
ff.stdin.close(); ff.wait(); print("screen",N/FPS)
