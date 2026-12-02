import sys; sys.path.insert(0,'generator')
from render import font, F_BLACK, F_BOLD, F_MED, F_SEMI, logo
from PIL import Image, ImageDraw
W,H=1080,1350; NAVY=(11,31,58); N2=(20,46,84); Y=(255,199,44); WH=(244,246,250)
BLUE=(0,90,200); RED=(214,40,40)
im=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(im)
# diagonal split glow
for i in range(0,W*2,70): d.line([(i,0),(i-H,H)],fill=N2,width=18)
def ctext(y,t,f,c=WH):
    w=d.textlength(t,font=f); d.text(((W-w)/2,y),t,font=f,fill=c)
lg=logo(96); im.paste(lg,(60,52),lg)
d.rounded_rectangle([W-430,70,W-60,128],29,fill=Y); f=font(F_BLACK,30)
t='PREDIKSI · ACL TWO'; d.text((W-245-d.textlength(t,font=f)/2,79),t,font=f,fill=NAVY)
ctext(190,'Matchday 6 · Grup E',font(F_SEMI,36),Y)
# shields
def shield(cx,cy,col,lab):
    s=150
    d.polygon([(cx-s,cy-s),(cx+s,cy-s),(cx+s,cy+20),(cx,cy+s+40),(cx-s,cy+20)],fill=col)
    d.polygon([(cx-s+16,cy-s+16),(cx+s-16,cy-s+16),(cx+s-16,cy+14),(cx,cy+s+18),(cx-s+16,cy+14)],outline=WH,width=6)
    f=font(F_BLACK,64); w=d.textlength(lab,font=f); d.text((cx-w/2,cy-60),lab,font=f,fill=WH)
pl=Image.open('posts/2026-12-02-persib/players.png').convert('RGBA')
pl=pl.crop(pl.getbbox()); sc=440/pl.height
pl=pl.resize((int(pl.width*sc),440))
im.paste(pl,((W-pl.width)//2,245),pl)
d.rounded_rectangle([W//2-70,250,W//2+70,330],20,fill=Y)
f=font(F_BLACK,64); ctext(254,'VS',f,NAVY)
d.text((W-215,250),'Ilustrasi: Istimewa',font=font(F_MED,18),fill=(170,180,200))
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
