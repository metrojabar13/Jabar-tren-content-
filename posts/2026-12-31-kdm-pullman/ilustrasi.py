"""Ilustrasi buatan sendiri: lapisan latar + hotel + depan (1080x1080) untuk reel KDM soal Pullman."""
import sys,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"generator"))
from PIL import Image,ImageDraw
from render import font,F_BOLD,F_SEMI
out=Path(sys.argv[1]);S=2;W=1080
NV=(11,31,58);KN=(255,199,44);PT=(244,241,232)
def lap():
    i=Image.new("RGBA",(W*S,W*S),(0,0,0,0));d=ImageDraw.Draw(i)
    q=lambda p:[tuple(int(v*S) for v in a) for a in p]
    return i,d,q
def simpan(i,n):i.resize((W,W),Image.LANCZOS).save(out/n)
def langit(d,a,b):
    for y in range(W*S):
        t=y/(W*S);d.line([(0,y),(W*S,y)],fill=tuple(int(a[k]+(b[k]-a[k])*t) for k in range(3)))
def label(d,x,y,t,w=KN):
    f=font(F_BOLD,38*S);l=d.textlength(t,font=f)
    d.rounded_rectangle([x*S-l/2-22*S,(y-32)*S,x*S+l/2+22*S,(y+32)*S],14*S,fill=NV);d.text((x*S,y*S),t,font=f,fill=w,anchor="mm")
def catatan(d,t="Ilustrasi, bukan skala sebenarnya"):
    f=font(F_SEMI,26*S);l=d.textlength(t,font=f);d.rounded_rectangle([40*S,24*S,68*S+l,68*S],10*S,fill=(11,31,58,200));d.text((54*S,46*S),t,font=f,fill=(235,238,245),anchor="lm")
def hotel(x0,x1,y0,teks):
    i,d,q=lap();d.rectangle(q([(x0,y0),(x1,960)]),fill=(58,82,116));d.rectangle(q([(x0,y0),(x0+26,960)]),fill=(44,64,94));d.rectangle(q([(x0-10,y0-16),(x1+10,y0+8)]),fill=(82,108,146))
    random.seed(4);n=6;w=(x1-x0-60)/n
    y=y0+40
    while y<900:
        for k in range(n):
            x=x0+44+k*w;d.rectangle(q([(x,y),(x+w-16,y+26)]),fill=(255,214,110) if random.random()<.45 else (112,140,178))
        y+=50
    label(d,(x0+x1)/2,y0-62,teks);return i
def tanah(d,q):
    d.rectangle(q([(0,940),(1080,1080)]),fill=(28,58,52));d.rectangle(q([(0,985),(1080,1080)]),fill=(36,42,54))
    for x in range(0,1080,150):d.rectangle(q([(x+30,1008),(x+100,1014)]),fill=(200,200,190))
def pohon(d,q,x,h=130):
    d.rectangle(q([(x-6,945-h*.5),(x+6,945)]),fill=(70,52,40));d.ellipse(q([(x-h*.36,945-h*1.15),(x+h*.36,945-h*.35)]),fill=(38,84,66))
for n,(a,b) in {"1":((30,62,108),(238,150,96)),"2":((24,48,92),(196,128,132))}.items():
    i,d,q=lap();langit(d,a,b);simpan(i,f"latar{n}.png")
simpan(hotel(640,1000,190,"Hotel Pullman"),"hotel1.png");simpan(hotel(660,1000,230,"Hotel bertingkat"),"hotel2.png")
# Gedung Sate
i,d,q=lap();tanah(d,q);AT=(120,66,52)
d.rectangle(q([(50,770),(590,945)]),fill=PT);d.polygon(q([(30,770),(610,770),(560,700),(80,700)]),fill=AT)
d.rectangle(q([(225,660),(415,945)]),fill=(252,250,243));d.polygon(q([(205,665),(435,665),(385,590),(255,590)]),fill=AT)
d.rectangle(q([(275,540),(365,592)]),fill=PT);d.polygon(q([(255,544),(385,544),(345,495),(295,495)]),fill=AT)
d.rectangle(q([(303,462),(337,497)]),fill=PT);d.polygon(q([(290,466),(350,466),(320,425)]),fill=AT)
d.line(q([(320,430),(320,362)]),fill=(40,40,46),width=5*S)
for k in range(6):d.ellipse(q([(313,366+k*10),(327,375+k*10)]),fill=(40,40,46))
for x in list(range(72,215,36))+list(range(432,580,36)):
    d.rectangle(q([(x,812),(x+20,870)]),fill=(74,92,112));d.pieslice(q([(x,800),(x+20,826)]),180,360,fill=(74,92,112))
    d.rectangle(q([(x,890),(x+20,930)]),fill=(74,92,112))
for x in (250,302,354):d.rectangle(q([(x,730),(x+34,800)]),fill=(74,92,112));d.pieslice(q([(x,712),(x+34,748)]),180,360,fill=(74,92,112))
d.rectangle(q([(292,850),(348,945)]),fill=(96,62,46));d.pieslice(q([(292,822),(348,878)]),180,360,fill=(96,62,46))
pohon(d,q,30);pohon(d,q,622,100);pohon(d,q,1040,150);label(d,320,300,"Gedung Sate",(255,255,255));catatan(d);simpan(i,"depan1.png")
# Gedung Pakuan (bentuk disederhanakan)
i,d,q=lap();tanah(d,q)
d.rectangle(q([(60,760),(600,945)]),fill=PT);d.polygon(q([(35,762),(625,762),(520,650),(140,650)]),fill=(104,70,60))
d.rectangle(q([(210,730),(450,945)]),fill=(252,250,243));d.polygon(q([(190,735),(470,735),(330,655)]),fill=(236,230,216))
for x in range(222,450,42):d.rectangle(q([(x,745),(x+16,935)]),fill=(214,208,194))
for x in (85,145,480,545):d.rectangle(q([(x,800),(x+34,905)]),fill=(74,92,112))
d.rectangle(q([(200,930),(460,948)]),fill=(214,208,194));pohon(d,q,30,150);pohon(d,q,630,110);pohon(d,q,1045,150)
label(d,330,385,"Gedung Pakuan",(255,255,255));catatan(d);simpan(i,"depan2.png")
# Sungai penuh sampah
i,d,q=lap();langit(d,(52,84,112),(168,160,140))
for x,h in ((40,250),(170,190),(290,300),(430,210),(560,270),(700,180),(820,290),(960,220)):
    d.rectangle(q([(x,520-h),(x+110,540)]),fill=(74,88,108))
    for yy in range(int(540-h),500,44):
        for xx in (x+18,x+62):d.rectangle(q([(xx,yy),(xx+26,yy+20)]),fill=(214,190,120) if (xx+yy)%3==0 else (98,114,136))
d.rectangle(q([(0,520),(1080,600)]),fill=(112,108,98));d.rectangle(q([(0,590),(1080,1080)]),fill=(70,92,84))
random.seed(9)
for _ in range(70):
    x=random.randint(0,1040);y=random.randint(620,1060);l=random.randint(40,150);d.line(q([(x,y),(x+l,y)]),fill=(92,116,106),width=3*S)
C=[(214,72,64),(240,240,236),(60,120,190),(240,190,60),(40,40,48),(110,160,90)]
for _ in range(150):
    y=640+int(random.random()**.8*380);x=random.randint(-10,1060);s=14+(y-600)*.07;c=random.choice(C);k=random.randint(0,2)
    if k==0:d.rounded_rectangle(q([(x,y),(x+s*2.4,y+s)]),5*S,fill=c);d.rectangle(q([(x+s*2.4,y+s*.25),(x+s*2.8,y+s*.75)]),fill=(250,250,250))
    elif k==1:d.polygon(q([(x,y+s),(x+s*.3,y),(x+s*1.4,y-s*.2),(x+s*2,y+s*.7),(x+s*1.3,y+s*1.3)]),fill=c)
    else:d.rectangle(q([(x,y),(x+s*1.5,y+s*1.1)]),fill=(178,140,96))
catatan(d,"Ilustrasi");simpan(i,"sungai.png")
