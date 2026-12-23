import sys; sys.path.insert(0,'generator')
from render import font, F_BLACK, F_BOLD, F_MED, F_SEMI, logo
from PIL import Image, ImageDraw
W,H=1080,1350; NAVY=(11,31,58); N2=(20,46,84); Y=(255,199,44); WH=(244,246,250); GR=(150,165,190); LT=(205,215,232)
D='posts/2026-12-23-nataru/'
im=Image.new('RGB',(W,H),NAVY); nv=Image.new('RGB',(W,H),NAVY)
PH=740; ph=Image.open(D+'foto.jpg').convert('RGB'); s=1.25
ph=ph.resize((int(ph.width*s),int(ph.height*s)),Image.LANCZOS).crop((20,0,20+W,PH)); im.paste(ph,(0,0))
g=Image.new('L',(1,PH)); [g.putpixel((0,y),int(255*max(0,(y-PH*.52)/(PH*.40))**1.2) if y<PH*.92 else 255) for y in range(PH)]
im.paste(nv.crop((0,0,W,PH)),(0,0),g.resize((W,PH)))
r=Image.new('L',(W,1)); [r.putpixel((x,0),int(238*min(1,max(0,(x-740)/130)))) for x in range(W)]
im.paste(nv.crop((0,0,W,PH)),(0,0),r.resize((W,PH)))   # redam teks layar di belakang
d=ImageDraw.Draw(im)
lg=logo(96); d.rounded_rectangle([56,48,56+lg.width-1,48+lg.height-1],20,fill=NAVY); im.paste(lg,(56,48),lg)
f=font(F_BLACK,24); t='LIBUR NATARU'; tw=d.textlength(t,font=f)
d.rounded_rectangle([W-96-tw,58,W-56,106],24,fill=Y); d.text((W-76-tw,68),t,font=f,fill=NAVY)
def wrap(t,f,w):
    L=['']
    for k in t.split():
        c=(L[-1]+' '+k).strip()
        if d.textlength(c,font=f)<=w or not L[-1]: L[-1]=c
        else: L.append(k)
    return L
fc=font(F_SEMI,20); t='Foto: Istimewa'; d.text((W-56-d.textlength(t,font=fc),556),t,font=fc,fill=(225,232,243))
fh=font(F_BLACK,72)
d.text((56,584),'Kepala Daerah Jangan',font=fh,fill=WH); d.text((56,664),'Pergi Saat Nataru',font=fh,fill=Y)
d.text((56,760),'Imbauan Gubernur Jabar Dedi Mulyadi, Rabu (23/12/2026)',font=font(F_MED,29),fill=LT)
y=822; cw=(W-112-40)/3; ch=222
for i,(a,b) in enumerate([('Siapa','Bupati, wali kota, kepala dinas, dan seluruh ASN'),('Kenapa','Harus siaga dan cepat merespons kalau ada masalah'),('Sanksinya','Administratif, berupa potongan tunjangan')]):
    x=56+i*(cw+20); d.rounded_rectangle([x,y,x+cw,y+ch],22,fill=N2)
    d.text((x+24,y+22),a,font=font(F_BLACK,34),fill=Y)
    fb=font(F_MED,26)
    for j,l in enumerate(wrap(b,fb,cw-44)): d.text((x+24,y+76+j*34),l,font=fb,fill=WH)
y+=ch+36
fq=font(F_BOLD,33); L=wrap('“Saya sih berharap tetap ada pada lingkungannya masing-masing. Gubernur juga kan tidak ke mana-mana, sekitar sini aja.”',fq,W-112-34)
d.rounded_rectangle([56,y+4,64,y+len(L)*44],4,fill=Y)
for l in L: d.text((90,y),l,font=fq,fill=WH); y+=44
d.text((90,y+8),'Dedi Mulyadi, di Bale Pakuan',font=font(F_MED,25),fill=GR)
f2=font(F_MED,21); d.text((56,H-60),'Sumber: Tribun Jabar (23/12/2026)',font=f2,fill=GR)
t='@jabar_tren'; f3=font(F_BOLD,24); d.text((W-56-d.textlength(t,font=f3),H-62),t,font=f3,fill=WH)
im.save(D+'slide-01.jpg',quality=93); print('kutipan selesai',y+40)
