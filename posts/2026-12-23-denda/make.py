"""Reel tanpa narator: video di atas, teks bergulir pelan dengan kecepatan tetap."""
import json,subprocess,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
H0=Path(__file__).parent; sys.path.insert(0,str(H0.parents[1]/"generator"))
from render import font,F_BLACK,F_BOLD,F_MED,logo
W,H,VH,FPS=1080,1920,720,30
NAVY=(11,31,58);YEL=(255,199,44);WHITE=(255,255,255)
S0,S1,SPEED,HOLD0,HOLD1=965,1650,75,1.2,2.8   # px/dtk; jeda awal & akhir
L=json.load(open(H0/"naskah.json"))
rows=[];y=0;dd=ImageDraw.Draw(Image.new("RGB",(9,9)))
for ln in L:
    if not ln: y+=50; continue
    big=any(w.startswith("#") for w in ln); lh=114 if big else 86
    ws=[];x=80
    for t in ln:
        st=t[0] if t[0] in "*#" else ""; t=t.lstrip("*#")
        f=font(F_BLACK,94) if st=="#" else font(F_BLACK if st else F_BOLD,64)
        ws.append((t,st,x,f)); x+=dd.textlength(t,font=f)+17
    assert x<W-40,(ln,x)
    rows.append((y,lh,ws)); y+=lh
TH=y;txt=Image.new("RGB",(W,TH),NAVY);d=ImageDraw.Draw(txt)
for y,lh,ws in rows:
    for t,st,x,f in ws: d.text((x,y+lh*.8),t,font=f,fill=YEL if st else WHITE,anchor="ls")
txt=np.asarray(txt,np.float32);sh=S1-S0
a,b=-70,TH-sh+230;T=round(HOLD0+(b-a)/SPEED+HOLD1,1);N=int(T*FPS)
t=np.arange(-60,N+60)/FPS;p=np.clip(a+(t-HOLD0)*SPEED,a,b);k=np.hanning(41);k/=k.sum()
pos=np.convolve(p,k,"same")[60:-60]
m=np.ones(sh);m[:60]=np.linspace(0,1,60);m[-120:]=np.linspace(1,0,120);m=m[:,None,None];nv=np.array(NAVY,np.float32)
bg=Image.new("RGB",(W,H),NAVY);d=ImageDraw.Draw(bg)
d.text((80,752),"UANG NEGARA · SELASA, 22/12/2026",font=font(F_BOLD,30),fill=(170,188,214))
d.text((76,785),"Rp23,97 TRILIUN",font=font(F_BLACK,112),fill=YEL)
d.rectangle([80,933,W-80,936],fill=(50,76,112))
d.text((80,1676),"Video: wiky.dy  ·  Sumber: VOI, Tangsel Pos",font=font(F_MED,25),fill=(150,168,196))
d.text((80,1712),"@jabar_tren",font=font(F_BOLD,28),fill=WHITE)
bg=np.asarray(bg).copy()
gr=np.zeros((VH,1,1),np.float32);gr[:170,0,0]=np.linspace(.6,0,170);gr[-170:,0,0]=np.linspace(0,1,170)
lg=np.asarray(logo(96)).astype(np.float32);la=lg[...,3:]/255
dec=subprocess.Popen(["ffmpeg","-v","quiet","-i",str(H0/"k-atas.mp4"),"-vf",f"crop=1080:{VH}:0:60","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
print("durasi",T,"tinggi teks",TH,flush=True)
en=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-stream_loop","-1","-i",str(H0/"../../aset/musik/lofi-hujan.mp3"),
"-filter_complex",f"[1:a]loudnorm=I=-15:TP=-1.5,aresample=48000,afade=t=in:d=0.4,afade=t=out:st={T-2}:d=2[a]",
"-map","0:v","-map","[a]","-t",str(T),"-c:v","libx264","-profile:v","high","-level","4.1","-preset","veryfast","-b:v","2300k","-maxrate","3200k","-bufsize","6000k","-g","60","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-ac","2","-movflags","+faststart",sys.argv[1]],stdin=subprocess.PIPE)
f=bg.copy();v=None
for n in range(N):
    q=dec.stdout.read(W*VH*3)
    if len(q)==W*VH*3: v=np.frombuffer(q,np.uint8).reshape(VH,W,3)
    f[:VH]=v
    for r in (slice(0,170),slice(VH-170,VH)): f[r]=(v[r]*(1-gr[r])+nv*gr[r]).astype(np.uint8)
    z=f[70:70+lg.shape[0],70:70+lg.shape[1]];z[:]=(z*(1-la)+lg[...,:3]*la).astype(np.uint8)
    i0=int(np.floor(pos[n]));fr=pos[n]-i0
    w=np.broadcast_to(nv,(sh+1,W,3)).copy();s=max(0,-i0);e=min(sh+1,TH-i0);w[s:e]=txt[i0+s:i0+e]
    w=w[:-1]*(1-fr)+w[1:]*fr
    f[S0:S1]=(nv+(w-nv)*m).astype(np.uint8)
    en.stdin.write(f.tobytes())
en.stdin.close();en.wait()
