"""Susun reel cuaca malam tahun baru dari bmkg.json + latar.mp4. Jalankan dari root repo."""
import json,sys,subprocess as sp,tempfile
sys.path.insert(0,"generator")
from render import font,F_BOLD,F_MED,F_BLACK,F_SEMI
from PIL import Image,ImageDraw
D="posts/2026-12-31-cuaca-tahun-baru/";R=json.load(open(D+"bmkg.json"))
if any(isinstance(v,str) for v in R.values()): sys.exit("data BMKG tidak lengkap")
Y=(255,199,44);N=(11,31,58);W="white";B=(120,190,255);G=(200,212,230)
J=["2026-12-31 17:00:00","2026-12-31 20:00:00","2026-12-31 23:00:00"];V=list(R.values())
h=lambda j:[v["nama"] for v in V if "Hujan" in v["jam"][j]["cuaca"]]
A=[h(j) for j in J];c=[len(a) for a in A]
def ikon(d,x,y,w,s=1.0):
    if "Cerah" in w:  # bulan sabit
        from math import cos,sin,atan2,pi
        (ax,ay,r),(bx,by,q)=(17,-15,14),(9,-20,12)
        o=[(ax+r*cos(t*pi/180),ay+r*sin(t*pi/180)) for t in range(-150,210,3)]
        o=[z for z in o if (z[0]-bx)**2+(z[1]-by)**2>=q*q]
        u=[(bx+q*cos(t*pi/180),by+q*sin(t*pi/180)) for t in range(-150,210,3)]
        u=[z for z in u if (z[0]-ax)**2+(z[1]-ay)**2<=r*r]
        c0=(ax-bx,ay-by);k0=atan2(c0[1],c0[0])
        w0=lambda z,cx,cy:(atan2(z[1]-cy,z[0]-cx)-k0+pi)%(2*pi)
        o.sort(key=lambda z:w0(z,ax,ay));u.sort(key=lambda z:-w0(z,bx,by))
        d.polygon([(x+z[0]*s,y+z[1]*s) for z in o+u],fill=Y)
    k=W if "Hujan" not in w else (165,185,210)
    d.ellipse((x-22*s,y-12*s,x+2*s,y+10*s),fill=k);d.ellipse((x-12*s,y-22*s,x+14*s,y+8*s),fill=k);d.ellipse((x+2*s,y-12*s,x+24*s,y+10*s),fill=k);d.rounded_rectangle((x-20*s,y-2*s,x+22*s,y+10*s),6*s,fill=k)
    if "Hujan" in w:
        for q in (-12,0,12): d.line((x+q*s,y+13*s,x+(q-5)*s,y+24*s),fill=B,width=max(2,int(4*s)))
    if "Petir" in w: d.polygon([(x+q*s,y+r*s) for q,r in ((4,4),(-6,18),(1,18),(-3,30),(10,13),(3,13))],fill=Y)
def kartu(jam,n,ket,w):
    im=Image.new("RGBA",(1080,1920),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle((120,650,960,1150),36,fill=(*N,225))
    d.text((540,722),jam,font=font(F_BLACK,64),fill=Y,anchor="mm");ikon(d,330,935,w,4.2)
    d.text((690,890),str(n),font=font(F_BLACK,190),fill=W,anchor="mm")
    for i,l in enumerate(ket): d.text((690,1025+i*48),l,font=font(F_BOLD,38),fill=W,anchor="mm")
    return im
def tabel():
    im=Image.new("RGBA",(1080,1920),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle((36,610,1044,1600),30,fill=(*N,232))
    for k in (0,1):
        x=62+k*494
        d.text((x,660),"Cek daerahmu" if k==0 else "Pukul",font=font(F_BLACK,30),fill=Y if k==0 else G,anchor="lm")
        for i,t in enumerate(("17","20","23")): d.text((x+262+i*60,660),t,font=font(F_BOLD,26),fill=G,anchor="mm")
    d.text((556,1524),"Angka kuning: suhu pukul 23.00",font=font(F_MED,27),fill=G,anchor="lm")
    for i,v in enumerate(V):
        x=62+(i//14)*494;y=718+(i%14)*62
        d.text((x,y),v["nama"].replace("Kab. Bandung Barat","Bandung Barat").replace("Kab. ","Kab. "),font=font(F_SEMI,25),fill=W,anchor="lm")
        for q,j in enumerate(J): ikon(d,x+262+q*60,y,v["jam"][j]["cuaca"],0.85)
        d.text((x+462,y),f'{v["jam"][J[2]]["t"]}°',font=font(F_BLACK,29),fill=Y,anchor="rm")
    return im
T=tempfile.mkdtemp()
P=[(kartu("PUKUL 17.00",c[0],["dari 27 daerah","diprakirakan hujan"],"Hujan"),5,9.5),(kartu("PUKUL 20.00",c[1],["dari 27 daerah","diprakirakan hujan"],"Hujan"),9.5,14.5),(kartu("PUKUL 23.00",c[2],["dari 27 daerah","diprakirakan hujan"],"Hujan" if c[2] else "Cerah Berawan"),14.5,19.5),(tabel(),19.5,29.5)]
a=["-i",D+"latar.mp4"];f="[0:v]null[v0]"
for i,(im,s,e) in enumerate(P):
    im.save(f"{T}/{i}.png");a+=["-i",f"{T}/{i}.png"];f+=f";[v{i}][{i+1}:v]overlay=enable='between(t,{s},{e-0.02})'[v{i+1}]"
a+=["-i","aset/musik/ceria-2.mp3"]
f+=f";[5:a]atrim=0:34,asetpts=PTS-STARTPTS,loudnorm=I=-15:TP=-1.5,aresample=48000,afade=t=in:d=0.3,afade=t=out:st=33:d=1[a]"
sp.run(["ffmpeg","-v","error","-y",*a,"-filter_complex",f,"-map","[v4]","-map","[a]","-c:v","libx264","-crf","16","-preset","veryfast","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-t","34",D+"k-1.mp4"],check=True)
def sebut(l):
    l=[x.replace("Kab. ","Kabupaten ") if x=="Kab. Cirebon" else x.replace("Kab. ","") for x in l]
    return l[0] if len(l)==1 else ", ".join(l[:-1])+", dan "+l[-1]
t20="Pukul 20.00 tidak ada daerah yang diprakirakan hujan." if not c[1] else (f"Yang masih hujan: {sebut(A[1])}." if c[1]<=7 else f"Masih {c[1]} daerah yang diprakirakan hujan.")
t23="Menjelang tengah malam, seluruh daerah berawan atau cerah berawan." if not c[2] else (f"Menjelang tengah malam, yang masih hujan: {sebut(A[2])}." if c[2]<=6 else f"Menjelang tengah malam, {c[2]} daerah masih diprakirakan hujan.")
buka="Sore masih hujan, tapi menjelang tengah malam diprakirakan reda." if c[0] and not c[2] else "Begini prakiraan BMKG untuk 27 kabupaten/kota di Jawa Barat."
X=[(0.6,4.9,buka),(5.1,9.3,"Sore hari, sebagian besar daerah diprakirakan hujan." if c[0]>13 else "Sore hari, hujan diprakirakan turun di sebagian daerah."),(9.6,14.3,t20),(14.6,19.3,t23),(29.6,34,"Prakiraan bisa berubah. Tetap bawa payung atau jas hujan, ya. Barudak tahun baruan di mana?")]
json.dump({"judul":["Malam Tahun Baru di Jabar,","Hujan atau Cerah?"],"judul_y":470,"judul_tetap":True,"cover_dtk":2.5,"suasana":"ceria","kredit":"Video: Istimewa | Data: BMKG","suara_asli":True,"klip":[{"src":"k-1.mp4","ss":0,"dur":34}],"teks":[x[2] for x in X],"teks_mulai":[x[0] for x in X],"teks_lama":[round(x[1]-x[0],2) for x in X]},open(D+"teks.json","w"),ensure_ascii=False,indent=1)
s=[v["jam"][J[2]]["t"] for v in V];bdg=R["73"]["jam"][J[2]]
cap=f"""Prakiraan cuaca malam Tahun Baru 2027 di Jawa Barat, Kamis (31/12/2026).

🕔 Pukul 17.00: {c[0]} dari 27 kabupaten/kota diprakirakan hujan.
🕗 Pukul 20.00: """+("tidak ada yang diprakirakan hujan." if not c[1] else f"{c[1]} daerah masih hujan"+(f", yaitu {sebut(A[1])}." if c[1]<=7 else "."))+"\n🕚 Pukul 23.00: "+("tidak ada hujan, semua berawan atau cerah berawan." if not c[2] else f"{c[2]} daerah masih hujan"+(f", yaitu {sebut(A[2])}." if c[2]<=7 else "."))+f"""

Suhu pukul 23.00 sekitar {min(s)}–{max(s)}°C. Kota Bandung {bdg['cuaca'].lower()}, {bdg['t']}°C.

Prakiraan ini diambil dari satu kecamatan di tiap kabupaten/kota dan bisa berubah. Tetap siapkan payung atau jas hujan, lalu cek Info BMKG sebelum berangkat.

Barudak tahun baruan di mana? 👇

Video: Istimewa
Sumber: BMKG

#jabartren #lebihtahujabar #CuacaJabar #TahunBaru2027 #BMKG"""
json.dump({"type":"reel","status":"draft","files":["reel.mp4"],"cover":"cover.jpg","caption":cap},open(D+"post.json","w"),ensure_ascii=False,indent=2)
sp.run([sys.executable,".claude/skills/jabar-tren-konten/scripts/reel_teks.py",D+"teks.json"],check=True)
print(c,"\n"+cap)
