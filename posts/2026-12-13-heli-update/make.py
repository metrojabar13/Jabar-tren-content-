import sys, math; sys.path.insert(0,'generator')
from render import font, F_BLACK, F_BOLD, F_MED, F_SEMI, logo
from PIL import Image, ImageDraw
W,H=1080,1350; NAVY=(11,31,58); N2=(20,46,84); N3=(35,64,107); Y=(255,199,44); WH=(244,246,250); GR=(150,165,190); RED=(255,110,95)
D='posts/2026-12-13-heli-update/'
im=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(im)
# exploratif: grid + arc radar + garis diagonal
for x in range(0,W,54): d.line([(x,0),(x,H)],fill=(18,40,70),width=1)
for y in range(0,H,54): d.line([(0,y),(W,y)],fill=(18,40,70),width=1)
for r in range(180,900,120): d.arc([W-r+80,-r+200,W+80+0,-r+200+2*r],start=180,end=270,fill=(28,58,96),width=2)
for i in range(-H,W,46): d.line([(i,H),(i+H,0)],fill=(15,36,64),width=14)
lg=logo(84); im.paste(lg,(56,50),lg)
f=font(F_BLACK,24); t='UPDATE'; tw=d.textlength(t,font=f)
d.rounded_rectangle([W-60-tw-44,64,W-56,112],24,fill=Y); d.text((W-78-tw,75),t,font=f,fill=NAVY)
# angka raksasa
d.text((44,160),'6',font=font(F_BLACK,520),fill=Y)
d.text((470,330),'PRAJURIT',font=font(F_BLACK,74),fill=WH)
d.text((470,410),'GUGUR',font=font(F_BLACK,74),fill=WH)
d.rectangle([470,500,470+420,512],fill=RED)
d.text((470,530),'1 selamat, dirawat',font=font(F_BOLD,36),fill=WH)
d.text((470,578),'RS Dustira, Cimahi',font=font(F_MED,30),fill=GR)
# kartu fakta
cards=[('Bell 412EP','Helikopter Penerbad\nHA-5176'),('13.00 WIB','Minggu, 13/12/2026\nRancabali, Ciwidey'),('7 orang','Penumpang\nsaat kejadian')]
y=740
for i,(big,small) in enumerate(cards):
    x=56+i*326
    d.rounded_rectangle([x,y,x+300,y+230],22,fill=N2)
    d.rectangle([x,y,x+300,y+8],fill=Y)
    d.text((x+24,y+40),big,font=font(F_BLACK,40 if len(big)<10 else 34),fill=Y)
    yy=y+120
    for ln in small.split('\n'): d.text((x+24,yy),ln,font=font(F_MED,25),fill=WH); yy+=32
# garis waktu kronologi
d.text((56,1010),'YANG DILAPORKAN HARI INI',font=font(F_BLACK,26),fill=GR)
pts=['Latihan TNI, helikopter jatuh di Rancabali','Enam korban dinyatakan meninggal dunia','Tim DVI Polda Jabar lakukan identifikasi']
yy=1055
for p in pts:
    d.ellipse([60,yy+10,78,yy+28],fill=Y); d.text((96,yy),p,font=font(F_SEMI,30),fill=WH); yy+=52
d.text((56,H-70),'Sumber: CNN Indonesia, Media Indonesia, Fin.co.id, keterangan Polresta Bandung',font=font(F_MED,19),fill=GR)
im.save(D+'slide-01.jpg',quality=92); print('ok')
