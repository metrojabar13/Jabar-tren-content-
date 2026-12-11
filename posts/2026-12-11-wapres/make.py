import sys; sys.path.insert(0,'generator')
from render import font, F_BLACK, F_BOLD, F_MED, F_SEMI, logo
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
W,H=1080,1350; NAVY=(11,31,58); N2=(20,46,84); N3=(35,64,107); Y=(255,199,44); WH=(244,246,250); GR=(150,165,190)
D='posts/2026-12-11-wapres/'
im=Image.new('RGB',(W,H),NAVY)
ph=Image.open(D+'foto.jpg').convert('RGB'); PH=560
s=max(W/ph.width,PH/ph.height); ph=ph.resize((int(ph.width*s),int(ph.height*s)),Image.LANCZOS)
ph=ph.filter(ImageFilter.UnsharpMask(2,60,2))
x0=min(ph.width-W,int(ph.width*0.12)); ph=ph.crop((x0,0,x0+W,PH)); im.paste(ph,(0,0))
g=Image.new('L',(1,PH))
for y in range(PH): g.putpixel((0,y),int(255*max(0,(y-PH*0.6)/(PH*0.4))**1.3))
im.paste(Image.new('RGB',(W,PH),NAVY),(0,0),g.resize((W,PH)))
top=Image.new('L',(1,170))
for y in range(170): top.putpixel((0,y),int(160*(1-y/170)))
im.paste(Image.new('RGB',(W,170),(5,15,30)),(0,0),top.resize((W,170)))
d=ImageDraw.Draw(im)
lg=logo(88); im.paste(lg,(56,48),lg)
f=font(F_BLACK,24); t='NASIONAL'; tw=d.textlength(t,font=f)
d.rounded_rectangle([W-80-tw,58,W-40,106],24,fill=Y); d.text((W-60-tw,69),t,font=f,fill=NAVY)
fc=font(F_SEMI,20); t='Foto: Istimewa'; d.text((W-48-d.textlength(t,font=fc),PH-150),t,font=fc,fill=(220,228,240))
y=470
d.text((56,y),'Amran Sulaiman',font=font(F_BLACK,72),fill=WH); y+=84
d.text((56,y),'Resmi Jadi Wapres',font=font(F_BLACK,72),fill=Y); y+=96
d.text((56,y),'Gantikan Gibran untuk sisa masa jabatan 2024–2029',font=font(F_MED,29),fill=(205,215,232)); y+=58
# dukungan
stats=[('715','dari 727 anggota\nMPR hadir',WH),('715','setuju Amran\n(semua yang hadir)',Y),('2','calon diusulkan,\ntanpa voting',WH)]
bw=(W-80-40)//3
for i,(n,l,c) in enumerate(stats):
    bx=40+i*(bw+20); d.rounded_rectangle([bx,y,bx+bw,y+150],22,fill=N2 if i!=1 else N3)
    fn=font(F_BLACK,56); d.text((bx+28,y+14),n,font=fn,fill=c)
    yy=y+86
    for ln in l.split('\n'):
        d.text((bx+28,yy),ln,font=font(F_MED,22),fill=(205,215,232)); yy+=27
y+=172
# timeline
d.rounded_rectangle([40,y,W-40,y+196],26,fill=N2)
steps=[('12 Nov','Gibran ajukan\nmundur ke MPR'),('23 Nov','Prabowo usulkan\nAmran & Sugiono'),('11 Des','Sugiono mundur,\nAmran ditetapkan')]
cx=[200,540,880]; ly=y+50
d.line([cx[0],ly,cx[2],ly],fill=N3,width=6)
for i,(dt,tx) in enumerate(steps):
    c=Y if i==2 else WH
    d.ellipse([cx[i]-14,ly-14,cx[i]+14,ly+14],fill=c)
    ft=font(F_BLACK,30); d.text((cx[i]-d.textlength(dt,font=ft)/2,y+18-6),dt,font=ft,fill=c) if False else None
    d.text((cx[i]-d.textlength(dt,font=ft)/2,ly+22),dt,font=ft,fill=c)
    fs=font(F_MED,23); yy=ly+64
    for l in tx.split('\n'):
        d.text((cx[i]-d.textlength(l,font=fs)/2,yy),l,font=fs,fill=(205,215,232)); yy+=29
y+=218
# profile chips
d.text((56,y),'PROFIL SINGKAT',font=font(F_BLACK,25),fill=Y); y+=42
items=[('Lahir','Bone, Sulsel, 27 April 1968'),('Jabatan sebelumnya','Menteri Pertanian (2014–2019, 2023–2026)'),('Pendidikan','S1–S3 Pertanian Universitas Hasanuddin')]
for k,v in items:
    d.text((56,y),k,font=font(F_SEMI,25),fill=GR); d.text((330,y),v,font=font(F_BOLD,26),fill=WH); y+=40
f2=font(F_MED,19); t='Sumber: CNN Indonesia, IDX Channel, Periskop, detikSulsel'
d.text(((W-d.textlength(t,font=f2))/2,H-50),t,font=f2,fill=GR)
im.save(D+'slide-01.jpg',quality=92); print('ok',y)
