"""Reel berita gaya teks bergantian: video penuh + kotak judul + caption fade + outro logo."""
import subprocess,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
D=Path(__file__).parent;sys.path.insert(0,str(D.parents[1]/"generator"))
from render import font,F_BLACK,F_BOLD,F_SEMI,logo
W,H=1080,1920;NAVY=(11,31,58);YEL=(255,199,44)
TMP=Path(sys.argv[1]);TMP.mkdir(exist_ok=True)
JUDUL=["Ini Bukan Bata Merah,","Ini Uang Rp23,97 Triliun!"]
TEKS=["Kejaksaan Agung menyerahkan Rp23,97 triliun ke Kementerian Keuangan, Selasa (22/12).",
"Penyerahan uang negara ini disaksikan langsung Presiden Prabowo Subianto di Jakarta.",
"Paling besar dari penerimaan pajak, yaitu Rp18,45 triliun.",
"Lalu Rp3,18 triliun dari penyelamatan keuangan negara, dan sekitar Rp2,3 triliun denda kehutanan.",
"Kalau dihitung selembar per detik, butuh 7 tahun lebih. Belum dipotong makan siang.",
"Admin ngitung saldo sendiri cuma sedetik. Langsung ketemu, langsung sedih.",
"Semoga uangnya balik lagi ke rakyat. Soalnya, jalan berlubang juga butuh pemulihan.",
"Enaknya dipakai buat apa? Yang jawab “transfer ke saya”, silakan antre."]
T0,DUR,STEP,OUT=4.2,4.3,4.6,3.0
END=T0+len(TEKS)*STEP;T=END+OUT
def kosong(): return Image.new("RGBA",(W,H),(0,0,0,0))
def bayang(draw):
    s=kosong();draw(ImageDraw.Draw(s),(0,0,0,255));s=s.filter(ImageFilter.GaussianBlur(9))
    s=Image.alpha_composite(s,s);im=Image.alpha_composite(kosong(),s);draw(ImageDraw.Draw(im),(255,255,255,255));return im
im=bayang(lambda d,c:d.text((80,262),"Video: wiky.dy",font=font(F_BOLD,34),fill=c,stroke_width=2 if c[0]==0 else 0,stroke_fill=c))
lg=logo(120);x=W-80-lg.width;ImageDraw.Draw(im).rounded_rectangle([x,220,x+lg.width-1,220+lg.height-1],24,fill=NAVY+(255,));im.alpha_composite(lg,(x,220));im.save(TMP/"tetap.png")
im=kosong();d=ImageDraw.Draw(im);f=font(F_BLACK,60);w=max(d.textlength(t,font=f) for t in JUDUL)+90
x=(W-w)/2;d.rounded_rectangle([x,1090,x+w,1290],22,fill=NAVY+(255,))
for i,t in enumerate(JUDUL): d.text((W/2,1147+i*84),t,font=f,fill=YEL if i else (255,255,255),anchor="mm")
im.save(TMP/"judul.png")
f=font(F_BOLD,56)
for n,t in enumerate(TEKS):
    L=[""]
    for k in t.split():
        c=(L[-1]+" "+k).strip()
        if d.textlength(c,font=f)>820: L.append(k)
        else: L[-1]=c
    y0=1560-len(L)*72
    def g(dr,c):
        for i,l in enumerate(L): dr.text((110,y0+i*72),l,font=f,fill=c,stroke_width=4,stroke_fill=(0,0,0,255))
    bayang(g).save(TMP/f"t{n}.png")
im=Image.new("RGB",(W,H),NAVY);d=ImageDraw.Draw(im);lg=logo(300);im.paste(lg,((W-lg.width)//2,740),lg)
d.text((W/2,1130),"@jabar_tren",font=font(F_BOLD,54),fill="white",anchor="mm")
d.text((W/2,1200),"Lebih tahu Jabar",font=font(F_SEMI,38),fill=YEL,anchor="mm");im.save(TMP/"outro.png")
if not (TMP/"bg.mp4").exists():
    S=str(D/"k-src.mp4");ps=[]
    # potongan bebas judul & tabel; watermark kecil dihapus dengan delogo (tertutup posisi caption)
    for nm,ss,dur,cr in [("A",0,1.6,"362:643:200:637"),("B",1.75,2.6,"362:643:20:637"),("C",7.15,3.1,"362:643:90:637"),("D",12.1,4.55,"518:920:101:360"),("E",16.65,4.55,"518:920:101:360")]:
        ps.append(subprocess.Popen(["ffmpeg","-v","error","-y","-ss",str(ss),"-t",str(dur),"-i",S,"-an","-vf",f"delogo=x=300:y=1090:w=122:h=38,crop={cr},minterpolate=fps=60:mi_mode=mci:me_mode=bidir:vsbmc=0,setpts=2*PTS,fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.6,setsar=1,format=yuv420p","-c:v","libx264","-crf","17","-preset","veryfast",str(TMP/f"{nm}.mp4")]))
    assert all(p.wait()==0 for p in ps)
    ps=[subprocess.Popen(["ffmpeg","-v","error","-y","-i",str(TMP/f"{n}.mp4"),"-vf","reverse","-c:v","libx264","-crf","17","-preset","veryfast",str(TMP/f"{n}r.mp4")]) for n in "AC"]
    [p.wait() for p in ps]
    (TMP/"l").write_text("".join(f"file {n}.mp4\n" for n in ["A","B","C","D","E","Cr","Ar"]))
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-i",str(TMP/"l"),"-c","copy",str(TMP/"bg.mp4")],check=True)
ins=["-i",str(TMP/"bg.mp4"),"-i",str(TMP/"tetap.png")];fc=["[0:v]tpad=stop_mode=clone:stop_duration=8[b]","[b][1:v]overlay[v0]"];cur="v0"
for i,(n,s,e) in enumerate([("judul",0,T0-.3)]+[(f"t{i}",T0+i*STEP,T0+i*STEP+DUR) for i in range(len(TEKS))]):
    ins+=["-loop","1","-framerate","30","-t",f"{e-s:.2f}","-i",str(TMP/f"{n}.png")];j=i+2
    fi="" if n=="judul" else "fade=in:d=0.4:alpha=1,"
    fc.append(f"[{j}:v]format=rgba,{fi}fade=out:st={e-s-.4:.2f}:d=0.4:alpha=1,setpts=PTS+{s:.2f}/TB[o{j}];[{cur}][o{j}]overlay=eof_action=pass[v{j}]");cur=f"v{j}"
j+=1;ins+=["-loop","1","-framerate","30","-t",str(OUT),"-i",str(TMP/"outro.png"),"-stream_loop","-1","-i",str(D/"../../aset/musik/lofi-hujan.mp3")]
fc.append(f"[{j}:v]format=rgba,fade=in:d=0.4:alpha=1,setpts=PTS+{END}/TB[z];[{cur}][z]overlay,format=yuv420p[v]")
fc.append(f"[{j+1}:a]loudnorm=I=-15:TP=-1.5,aresample=48000,afade=t=in:d=0.4,afade=t=out:st={T-2}:d=2[a]")
subprocess.run(["ffmpeg","-v","error","-y",*ins,"-filter_complex",";".join(fc),"-map","[v]","-map","[a]","-t",f"{T:.2f}","-r","30","-c:v","libx264","-profile:v","high","-level","4.1","-preset","veryfast","-b:v","2800k","-maxrate","3600k","-bufsize","7000k","-g","60","-c:a","aac","-b:a","128k","-ac","2","-movflags","+faststart",str(D/"reel.mp4")],check=True)
