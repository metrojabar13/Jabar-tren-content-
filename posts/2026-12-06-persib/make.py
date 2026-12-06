import sys; sys.path.insert(0,'generator')
from render import font, F_BLACK, F_BOLD, F_MED, F_SEMI, logo
from PIL import Image, ImageDraw
W,H=1080,1350; NAVY=(11,31,58); N2=(20,46,84); N3=(35,64,107); Y=(255,199,44); WH=(244,246,250)
GR=(150,165,190); BLUE=(70,140,255); GREEN=(40,190,120)
im=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(im)
for r in range(520,0,-8):
    a=int(26*(1-r/520)); c=tuple(min(255,NAVY[i]+a*(1 if i<2 else 2)) for i in range(3))
    d.ellipse([W/2-r*1.3,300-r,W/2+r*1.3,300+r],fill=c)
lg=logo(96); im.paste(lg,(60,52),lg)
f=font(F_BLACK,25); t='SUPER LEAGUE · PEKAN 12'; tw=d.textlength(t,font=f)
d.rounded_rectangle([W-80-tw,64,W-40,114],25,fill=Y); d.text((W-60-tw,75),t,font=f,fill=NAVY)
def ctext(t,y,f,c):
    d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
ctext('Persib Comeback di Surabaya!',178,font(F_BLACK,60),WH)
ctext('Gelora Bung Tomo · Minggu, 6 Desember 2026',256,font(F_MED,28),(205,215,232))
# scoreboard
y0=316; d.rounded_rectangle([40,y0,W-40,y0+250],28,fill=N2)
fn=font(F_BLACK,40); fsc=font(F_BLACK,120)
for name,col,cx,sc in [('PERSEBAYA',GREEN,250,'1'),('PERSIB',BLUE,W-250,'3')]:
    d.text((cx-d.textlength(name,font=fn)/2,y0+34),name,font=fn,fill=WH)
    d.rounded_rectangle([cx-50,y0+86,cx+50,y0+94],4,fill=col)
    d.text((cx-d.textlength(sc,font=fsc)/2,y0+96),sc,font=fsc,fill=Y if sc=='3' else WH)
ctext('–',y0+110,fsc,GR)
ctext('FT',y0+40,font(F_BLACK,30),GR)
fg=font(F_MED,22)
d.text((80,y0+218-4),'Rivera 45+3\' (pen)',font=fg,fill=GR)
t='Mutombo 48\' · Sekulic 78\' · Menalo 81\''; d.text((W-80-d.textlength(t,font=fg),y0+214),t,font=fg,fill=GR)
# stats
y1=y0+282; d.rounded_rectangle([40,y1,W-40,y1+542],28,fill=N2)
d.text((76,y1+26),'STATISTIK PERTANDINGAN',font=font(F_BLACK,26),fill=Y)
d.ellipse([W-330,y1+34,W-314,y1+50],fill=GREEN); d.text((W-306,y1+28),'Persebaya',font=font(F_SEMI,22),fill=WH)
d.ellipse([W-180,y1+34,W-164,y1+50],fill=BLUE); d.text((W-156,y1+28),'Persib',font=font(F_SEMI,22),fill=WH)
rows=[('Penguasaan bola',42,58,'%'),('Total tembakan',10,6,''),('Tembakan tepat sasaran',4,5,''),
      ('Umpan',302,420,''),('Akurasi umpan',84,88,'%'),('Tendangan sudut',3,0,''),
      ('Pelanggaran',20,17,''),('Kartu kuning',4,4,'')]
yy=y1+80; bx0,bx1=76,W-76; mid=W/2
fl=font(F_SEMI,24); fv=font(F_BLACK,30)
for lab,a,b,u in rows:
    d.text((bx0,yy),f'{a}{u}',font=fv,fill=WH if a>=b else GR)
    s=f'{b}{u}'; d.text((bx1-d.textlength(s,font=fv),yy),s,font=fv,fill=Y if b>a else (WH if b==a else GR))
    d.text((mid-d.textlength(lab,font=fl)/2,yy+4),lab,font=fl,fill=WH)
    by=yy+42; d.rounded_rectangle([bx0,by,bx1,by+10],5,fill=(16,38,70))
    tot=a+b or 1; wa=(mid-bx0-4)*a/max(a,b,1); wb=(bx1-mid-4)*b/max(a,b,1)
    if a: d.rounded_rectangle([mid-4-wa,by,mid-4,by+10],5,fill=GREEN)
    if b: d.rounded_rectangle([mid+4,by,mid+4+wb,by+10],5,fill=BLUE)
    yy+=56
# klasemen
y2=y1+562
d.rounded_rectangle([40,y2,W-40,y2+92],22,outline=N3,width=3)
d.text((76,y2+16),'KLASEMEN',font=font(F_BLACK,24),fill=Y)
d.text((76,y2+48),'Persib naik ke posisi 5 (22 poin) · Persebaya ke-12 (14 poin)',font=font(F_SEMI,24),fill=WH)
fs2=font(F_MED,19); t2='Sumber: detikSport, Bola.net, ANTARA, Okezone'
ctext(t2,H-88,fs2,GR)
ctext('Barudak, siapa man of the match versi kalian?',H-56,font(F_SEMI,30),WH)
im.save('posts/2026-12-06-persib/slide-01.jpg',quality=92); print('ok',y2+92)
