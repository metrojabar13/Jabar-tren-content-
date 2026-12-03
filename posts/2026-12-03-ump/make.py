import sys; sys.path.insert(0,'generator')
from render import font, F_BLACK, F_BOLD, F_MED, F_SEMI, logo
from PIL import Image, ImageDraw
W,H=1080,1350; NAVY=(11,31,58); N2=(20,46,84); Y=(255,199,44); WH=(244,246,250)
im=Image.new('RGB',(W,H),NAVY)
ph=Image.open('aset/foto/kdm/kdm-kompas.jpg').convert('RGB')
PH=800; sc=W/ph.width; ph=ph.resize((W,int(ph.height*sc))).crop((0,0,W,PH))
im.paste(ph,(0,0))
ov=Image.new('RGBA',(W,PH),(0,0,0,0)); od=ImageDraw.Draw(ov)
for y in range(PH):
    a=0
    if y<190: a=int(160*(1-y/190))
    if y>300: a=int(255*min(1,(y-300)/330))
    od.line([(0,y),(W,y)],fill=NAVY+(a,))
im.paste(ov,(0,0),ov); d=ImageDraw.Draw(im)
def wrap(t,f,maxw):
    out=[];cur=''
    for w in t.split():
        s=(cur+' '+w).strip()
        if d.textlength(s,font=f)<=maxw: cur=s
        else: out.append(cur);cur=w
    out.append(cur);return out
lg=logo(96); im.paste(lg,(60,52),lg)
f=font(F_BLACK,25); t='UMP JABAR 2027'; tw=d.textlength(t,font=f)
d.rounded_rectangle([W-80-tw,64,W-40,114],25,fill=Y); d.text((W-60-tw,75),t,font=f,fill=NAVY)
fc=font(F_MED,20); t='Foto: KOMPAS'; d.text((W-40-d.textlength(t,font=fc),126),t,font=fc,fill=(235,238,245))
# headline
fh=font(F_BLACK,62); y=540
for i,l in enumerate(wrap('KDM Jawab Kritik Airlangga soal UMP Jabar Rp3 Juta',fh,W-120)):
    d.text((60,y),l,font=fh,fill=Y if i==0 else WH); y+=72
# stat bar
y+=18
d.rounded_rectangle([60,y,W-60,y+110],24,fill=Y)
d.text((92,y+14),'Rp3.000.000',font=font(F_BLACK,58),fill=NAVY)
fs=font(F_SEMI,28); d.text((W-92-d.textlength('naik Rp682.399',font=fs),y+20),'naik Rp682.399',font=fs,fill=NAVY)
d.text((W-92-d.textlength('(+29,44%) dari 2026',font=fs),y+58),'(+29,44%) dari 2026',font=fs,fill=NAVY)
y+=134
pts=[('1','Kejar ketimpangan: Bekasi-Karawang di atas Rp6 juta, Banjar-Ciamis-Pangandaran sekitar Rp2,4 juta.'),
     ('2','Kenaikan ke Rp3 juta hanya terasa di beberapa daerah.'),
     ('3','Biaya industri bukan cuma upah. KDM juga soroti tarif listrik yang mahal.')]
fp=font(F_MED,30)
for n,t in pts:
    ls=wrap(t,fp,W-60-170); hh=max(84,len(ls)*40+30)
    d.rounded_rectangle([60,y,W-60,y+hh],20,outline=(35,64,107),width=3)
    d.ellipse([84,y+hh/2-28,140,y+hh/2+28],fill=Y)
    fn=font(F_BLACK,34); d.text((112-d.textlength(n,font=fn)/2,y+hh/2-22),n,font=fn,fill=NAVY)
    yy=y+(hh-len(ls)*40)/2
    for l in ls: d.text((168,yy),l,font=fp,fill=WH); yy+=40
    y+=hh+20
print('bottom',y)
fs2=font(F_MED,20); t2='Sumber: IDN Times, Pikiran Rakyat, Warta Ekonomi'; d.text(((W-d.textlength(t2,font=fs2))/2,H-112),t2,font=fs2,fill=(150,165,190))
ft=font(F_SEMI,30); t='Barudak, setuju UMP Jabar Rp3 juta?'
d.text(((W-d.textlength(t,font=ft))/2,H-66),t,font=ft,fill=WH)
im.save('posts/2026-12-03-ump/slide-01.jpg',quality=92)
