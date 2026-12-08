import sys; sys.path.insert(0,'generator')
from render import font, F_BLACK, F_BOLD, F_MED, F_SEMI, logo
from PIL import Image, ImageDraw, ImageFilter
W,H=1080,1350; NAVY=(11,31,58); N2=(20,46,84); N3=(35,64,107); Y=(255,199,44); WH=(244,246,250); GR=(150,165,190)
D='posts/2026-12-08-pengungsi/'
im=Image.new('RGB',(W,H),NAVY)
ph=Image.open(D+'foto.jpg').convert('RGB'); PH=640
s=max(W/ph.width,PH/ph.height); ph=ph.resize((int(ph.width*s),int(ph.height*s)),Image.LANCZOS)
x0=(ph.width-W)//2; ph=ph.crop((x0,0,x0+W,PH)); im.paste(ph,(0,0))
g=Image.new('L',(1,PH)); 
for y in range(PH): g.putpixel((0,y),int(255*max(0,(y-PH*0.55)/(PH*0.45))**1.4))
im.paste(Image.new('RGB',(W,PH),NAVY),(0,0),g.resize((W,PH)))
top=Image.new('L',(1,160)); 
for y in range(160): top.putpixel((0,y),int(150*(1-y/160)))
im.paste(Image.new('RGB',(W,160),(5,15,30)),(0,0),top.resize((W,160)))
d=ImageDraw.Draw(im)
lg=logo(88); im.paste(lg,(56,48),lg)
f=font(F_BLACK,24); t='KABAR JABAR'; tw=d.textlength(t,font=f)
d.rounded_rectangle([W-80-tw,58,W-40,106],24,fill=Y); d.text((W-60-tw,69),t,font=f,fill=NAVY)
fc=font(F_SEMI,20); t='Foto: Istimewa'; d.text((W-48-d.textlength(t,font=fc),PH-150),t,font=fc,fill=(220,228,240))
fh=font(F_BLACK,64); y=560
for line,c in [('189 Warga Terdampak',WH),('Konflik Papua Pulang',WH)]:
    d.text((56,y),line,font=fh,fill=c); y+=74
d.text((56,y+6),'Pemulangan dipimpin Gubernur Dedi Mulyadi',font=font(F_MED,30),fill=(205,215,232))
y+=70
cw=(W-112-2*20)/3
for i,(big,lab,sub) in enumerate([('189','orang','total dipulangkan'),('61','orang','tiba di Soekarno-Hatta, Selasa (8/12)'),('128','orang','menyusul, target tuntas Kamis')]):
    x=56+i*(cw+20)
    d.rounded_rectangle([x,y,x+cw,y+210],24,fill=N2)
    d.text((x+24,y+18),big,font=font(F_BLACK,72),fill=Y)
    d.text((x+24+d.textlength(big,font=font(F_BLACK,72))+10,y+56),lab,font=font(F_SEMI,24),fill=WH)
    fs=font(F_MED,23); words=sub.split(); line=''; yy=y+112
    for w_ in words:
        tt=(line+' '+w_).strip()
        if d.textlength(tt,font=fs)<=cw-44: line=tt
        else: d.text((x+24,yy),line,font=fs,fill=GR); yy+=30; line=w_
    d.text((x+24,yy),line,font=fs,fill=GR)
y+=236
for head,body in [('Warga luar Jabar ikut dibantu','Asal Jawa Tengah, Jawa Timur, Sumatera, dan Sumatera Utara.'),
                  ('Diantar sampai daerah asal','Dijemput armada travel dari bandara ke ibu kota kabupaten domisili.')]:
    d.rounded_rectangle([56,y+8,68,y+80],6,fill=Y)
    d.text((88,y),head,font=font(F_BLACK,30),fill=WH)
    d.text((88,y+44),body,font=font(F_MED,26),fill=(205,215,232))
    y+=104
f2=font(F_MED,19); t='Sumber: Tribun Jabar, Pemprov Jabar (8/12/2026)'
d.text(((W-d.textlength(t,font=f2))/2,H-56),t,font=f2,fill=GR)
im.save(D+'slide-01.jpg',quality=92); print('ok',y)
