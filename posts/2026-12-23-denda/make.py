"""Reel narasi bergulir: video di atas, teks bergulir pelan mengikuti suara."""
import json,subprocess,sys,wave
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
H0=Path(__file__).parent; sys.path.insert(0,str(H0.parents[1]/"generator"))
from render import font,F_BLACK,F_BOLD,F_MED,F_SEMI,logo
W,H,VH,FPS,T,DLY=1080,1920,860,30,53.4,0.3
NAVY=(11,31,58);YEL=(255,199,44);WHITE=(255,255,255);DIM=(84,104,134)
# baris: (kata@detik ...), * = kuning, # = angka besar kuning, baris kosong = jeda paragraf
L=json.load(open(H0/"naskah.json"))
S0,S1=1130,1640                      # jendela gulir
rows=[];y=0
dd=ImageDraw.Draw(Image.new("RGB",(9,9)))
for ln in L:
    if not ln: y+=46; continue
    big=any(w[0].startswith("#") for w in ln); lh=112 if big else 84
    ws=[];x=80
    for t,s in ln:
        st=t[0] if t[0] in "*#" else ""; t=t.lstrip("*#").replace("_"," ")
        f=font(F_BLACK,92) if st=="#" else font(F_BLACK if st else F_BOLD,62)
        ws.append((t,s,st,x,f)); x+=dd.textlength(t,font=f)+17
    assert x<W-50,(ln,x)
    rows.append((y,lh,ws)); y+=lh
TH=y+100
dim=Image.new("RGB",(W,TH),NAVY);bri=Image.new("RGB",(W,TH),NAVY)
a,b=ImageDraw.Draw(dim),ImageDraw.Draw(bri);words=[]
for y,lh,ws in rows:
    base=y+lh*.8
    for t,s,st,x,f in ws:
        a.text((x,base),t,font=f,fill=DIM,anchor="ls"); b.text((x,base),t,font=f,fill=YEL if st else WHITE,anchor="ls")
        words.append((s+DLY,int(x)-4,y,int(x+dd.textlength(t,font=f))+6,y+lh))
dim=np.asarray(dim,np.float32);bri=np.asarray(bri,np.float32);cur=dim.copy()
# posisi gulir: menerus dan halus
ts=[0]+[r[2][0][1]+DLY for r in rows]+[T];ys=[rows[0][0]-50]+[r[0]+r[1]/2 for r in rows]+[rows[-1][0]+90]
g=np.arange(-90,int(T*FPS)+90)/FPS; p=np.interp(g,ts,ys); k=np.exp(-.5*(np.arange(-60,61)/26)**2);k/=k.sum()
pos=np.convolve(np.pad(p,60,mode="edge"),k,"valid")[90:-90]
sh=S1-S0; m=np.ones(sh);m[:90]=np.linspace(0,1,90);m[-130:]=np.linspace(1,0,130);m=m[:,None,None]
nv=np.array(NAVY,np.float32)
# bingkai tetap
bg=Image.new("RGB",(W,H),NAVY);d=ImageDraw.Draw(bg)
d.text((80,905),"UANG NEGARA · SELASA, 22/12/2026",font=font(F_BOLD,30),fill=(170,188,214))
d.text((76,938),"Rp23,97 TRILIUN",font=font(F_BLACK,112),fill=YEL)
d.rectangle([80,1086,W-80,1089],fill=(50,76,112))
d.text((80,1672),"Video: wiky.dy  ·  Sumber: VOI, Tangsel Pos",font=font(F_MED,25),fill=(150,168,196))
d.text((80,1708),"@jabar_tren",font=font(F_BOLD,28),fill=WHITE)
bg=np.asarray(bg).copy()
gr=np.zeros((VH,1,1),np.float32);gr[:170,0,0]=np.linspace(.55,0,170);gr[-190:,0,0]=np.linspace(0,1,190)
lg=np.asarray(logo(96)).astype(np.float32);la=lg[...,3:]/255
def frames():
    pr=subprocess.Popen(["ffmpeg","-v","error","-i",str(H0/"k-atas.mp4"),"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    last=None
    while True:
        q=pr.stdout.read(W*VH*3)
        if len(q)==W*VH*3: last=np.frombuffer(q,np.uint8).reshape(VH,W,3)
        yield last
N=int(T*FPS);out=sys.argv[1]
en=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-i",str(H0/"suara.wav"),"-stream_loop","-1","-i",str(H0/"../../aset/musik/lofi-hujan.mp3"),
"-filter_complex",f"[1:a]aresample=48000[v];[2:a]aresample=48000,volume=.14,afade=t=out:st={T-1.5}:d=1.5[m];[v][m]amix=2:normalize=0,loudnorm=I=-14:TP=-1.5,aresample=48000[a]",
"-map","0:v","-map","[a]","-t",str(T),"-c:v","libx264","-profile:v","high","-level","4.1","-preset","veryfast","-b:v","3000k","-maxrate","3800k","-bufsize","7000k","-g","60","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-ac","2","-movflags","+faststart",out],stdin=subprocess.PIPE)
it=frames();done=set()
for n in range(N):
    t=n/FPS;v=next(it).astype(np.float32);v=v*(1-gr)+nv*gr
    v[70:70+lg.shape[0],70:70+lg.shape[1]]=v[70:70+lg.shape[0],70:70+lg.shape[1]]*(1-la)+lg[...,:3]*la
    for i,(s,x0,y0,x1,y1) in enumerate(words):
        if i in done or t<s-.08: continue
        q=min(1,(t-s+.08)/.2);x1=min(x1,W);cur[y0:y1,x0:x1]=dim[y0:y1,x0:x1]*(1-q)+bri[y0:y1,x0:x1]*q
        if q>=1: done.add(i)
    f=bg.copy();f[:VH]=v.astype(np.uint8)
    # posisi sub-piksel supaya gulirnya mulus
    top=pos[n]-sh*.42;i0=int(np.floor(top));fr=top-i0
    idx=np.arange(i0,i0+sh+1);w=np.where(((idx>=0)&(idx<TH))[:,None,None],cur[np.clip(idx,0,TH-1)],nv)
    w=w[:-1]*(1-fr)+w[1:]*fr
    f[S0:S1]=(nv+(w-nv)*m).astype(np.uint8)
    pb=int(W*t/T);f[:9]=60;f[:9,:pb]=YEL
    en.stdin.write(f.tobytes())
en.stdin.close();en.wait()
