import sys; sys.path.insert(0,'generator')
from render import font, F_BLACK, F_BOLD, F_MED, F_SEMI, logo
from PIL import Image, ImageDraw
W,H=1080,1350; NAVY=(11,31,58); N2=(20,46,84); Y=(255,199,44); WH=(244,246,250)
BLUE=(0,90,200); RED=(214,40,40)
im=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(im)
# diagonal split glow
for i in range(0,W*2,70): d.line([(i,0),(i-H,H)],fill=N2,width=18)
ph=Image.open('aset/foto/persib/duel-ayobandung.jpg').convert('RGB')
PH=720; sc=PH/ph.height; ph=ph.resize((int(ph.width*sc),PH)); x0=max(0,(ph.width-W)//2); ph=ph.crop((x0,0,x0+W,PH))
ph=ph.transpose(Image.FLIP_LEFT_RIGHT)
im.paste(ph,(0,0))
ov=Image.new('RGBA',(W,PH),(0,0,0,0)); od=ImageDraw.Draw(ov)
for y in range(PH):
    a=0
    if y<200: a=int(170*(1-y/200))
    if y>470: a=int(255*min(1,(y-470)/230))
    od.line([(0,y),(W,y)],fill=NAVY+(a,))
im.paste(ov,(0,0),ov); d=ImageDraw.Draw(im)
def ctext(y,t,f,c=WH):
    w=d.textlength(t,font=f); d.text(((W-w)/2,y),t,font=f,fill=c)
lg=logo(96); im.paste(lg,(60,52),lg)
d.rounded_rectangle([W-300,64,W-40,114],25,fill=Y); f=font(F_BLACK,25)
t='PREDIKSI · ACL TWO'; d.text((W-170-d.textlength(t,font=f)/2,75),t,font=f,fill=NAVY)

# shields
def shield(cx,cy,col,lab):
    s=150
    d.polygon([(cx-s,cy-s),(cx+s,cy-s),(cx+s,cy+20),(cx,cy+s+40),(cx-s,cy+20)],fill=col)
    d.polygon([(cx-s+16,cy-s+16),(cx+s-16,cy-s+16),(cx+s-16,cy+14),(cx,cy+s+18),(cx-s+16,cy+14)],outline=WH,width=6)
    f=font(F_BLACK,64); w=d.textlength(lab,font=f); d.text((cx-w/2,cy-60),lab,font=f,fill=WH)
def lg(path,h):
    l=Image.open(path).convert('RGBA'); l=l.crop(l.getbbox()); return l.resize((int(l.width*h/l.height),h))
for path,cx in [('aset/foto/persib/logo-viettel.png',250),('aset/foto/persib/logo-persib.png',830)]:
    l=lg(path,150); im.paste(l,(cx-l.width//2,450),l)
d.rounded_rectangle([W//2-70,490,W//2+70,570],20,fill=Y)
ctext(494,'VS',font(F_BLACK,64),NAVY)
t='Foto: Ayo Bandung/Irfan Al-Faritsi'; fc=font(F_MED,20); d.text((W-40-d.textlength(t,font=fc),126),t,font=fc,fill=(235,238,245))
f=font(F_BLACK,34)
for cx,t,c in [(250,'THE CONG-VIETTEL',RED),(830,'PERSIB BANDUNG',BLUE)]:
    w=d.textlength(t,font=f); d.rounded_rectangle([cx-w/2-22,612,cx+w/2+22,668],16,fill=c); d.text((cx-w/2,620),t,font=f,fill=WH)
# info bar
d.rounded_rectangle([60,695,W-60,775],22,fill=N2)
ctext(715,'Rabu, 2 Des 2026 · 17.00 WIB · Stadion Hang Day, Hanoi',font(F_SEMI,32))
# facts
facts=[('5/5','Persib menang di semua laga grup, 15 poin'),
       ('9-2','Gol Persib di fase grup, sudah juara Grup E'),
       ('1-0','Pertemuan pertama, penalti Mariano Peralta')]
y=800
for big,txt in facts:
    d.rounded_rectangle([60,y,W-60,y+84],20,outline=(35,64,107),width=3)
    fb=font(F_BLACK,52); d.text((92,y+10),big,font=fb,fill=Y)
    d.text((280,y+22),txt,font=font(F_MED,33),fill=WH); y+=98
# prediction
d.rounded_rectangle([60,y+10,W-60,y+150],26,fill=Y)
d.text((100,y+38),'PREDIKSI JABAR TREN',font=font(F_BLACK,34),fill=NAVY)
d.text((100,y+80),'Viettel vs Persib',font=font(F_SEMI,30),fill=NAVY)
sc='1 - 2'; f=font(F_BLACK,104); x0=W-110-d.textlength(sc,font=f); d.text((x0,y+12),sc,font=f,fill=NAVY)
fl=font(F_SEMI,24); d.text((W-100,y+66),'',font=fl,fill=NAVY)
ctext(H-72,'Barudak, tebak skornya di kolom komentar!',font(F_SEMI,32),WH)
im.save('posts/2026-12-02-persib/slide-01.jpg',quality=92)
