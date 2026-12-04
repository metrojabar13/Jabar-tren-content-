import sys; sys.path.insert(0,'generator')
from render import font, F_BLACK, F_BOLD, F_MED, F_SEMI, logo
from PIL import Image, ImageDraw
W,H=1080,1350; NAVY=(11,31,58); N2=(20,46,84); N3=(35,64,107); Y=(255,199,44); WH=(244,246,250)
SKY=(120,170,235); GR=(150,165,190)
im=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(im)
# glow
for r in range(520,0,-8):
    a=int(28*(1-r/520)); c=tuple(min(255,NAVY[i]+a*(1 if i<2 else 2)) for i in range(3))
    d.ellipse([W/2-r*1.3,330-r,W/2+r*1.3,330+r],fill=c)
lg=logo(96); im.paste(lg,(60,52),lg)
f=font(F_BLACK,25); t='HARGA GAWAI'; tw=d.textlength(t,font=f)
d.rounded_rectangle([W-80-tw,64,W-40,114],25,fill=Y); d.text((W-60-tw,75),t,font=f,fill=NAVY)

def phone(x,y,s,c):
    d.rounded_rectangle([x,y,x+34*s,y+62*s],7*s,outline=c,width=max(3,int(4*s)))
    d.line([x+12*s,y+54*s,x+22*s,y+54*s],fill=c,width=max(2,int(3*s)))
def laptop(x,y,s,c):
    d.rounded_rectangle([x+8*s,y,x+62*s,y+38*s],5*s,outline=c,width=max(3,int(4*s)))
    d.rounded_rectangle([x,y+42*s,x+70*s,y+50*s],3*s,fill=c)
def tablet(x,y,s,c):
    d.rounded_rectangle([x,y,x+50*s,y+64*s],7*s,outline=c,width=max(3,int(4*s)))
    d.ellipse([x+22*s,y+55*s,x+28*s,y+61*s],fill=c)
def chip(x,y,s,c):
    d.rounded_rectangle([x+10*s,y+10*s,x+50*s,y+50*s],5*s,outline=c,width=max(3,int(4*s)))
    for k in range(3):
        o=(18+k*12)*s
        for a,b,cc,dd in [(x+o,y,x+o,y+10*s),(x+o,y+50*s,x+o,y+60*s),(x,y+o,x+10*s,y+o),(x+50*s,y+o,x+60*s,y+o)]:
            d.line([a,b,cc,dd],fill=c,width=max(2,int(3*s)))
# icons row
phone(64,170,1.2,Y); laptop(126,186,1.15,Y); tablet(222,172,1.15,Y)
# headline
fh=font(F_BLACK,66)
d.text((60,262),'HP, Laptop & Tablet',font=fh,fill=WH)
d.text((60,338),'Makin Mahal!',font=fh,fill=Y)
fs=font(F_MED,30); d.text((60,424),'Chip memori disedot pusat data AI, harga gawai ikut naik.',font=fs,fill=(205,215,232))
# chart card
y0=486; d.rounded_rectangle([40,y0,W-40,y0+430],28,fill=N2)
d.text((76,y0+28),'KENAIKAN HARGA MENURUT IDC',font=font(F_BLACK,26),fill=Y)
d.text((76,y0+64),'global, dibanding tahun lalu',font=font(F_MED,22),fill=GR)
rows=[(chip,'Chip NAND (penyimpanan)','kuartal II 2026',63,SKY),
      (chip,'Chip DRAM (RAM)','kuartal II 2026',47,SKY),
      (laptop,'Harga rata-rata PC & laptop','kuartal IV 2026',34.8,Y),
      (phone,'Harga rata-rata HP','sepanjang 2026',28.7,Y)]
bx0,bx1=144,W-230; yy=y0+108
for ic,name,when,v,c in rows:
    if ic is phone: ic(84,yy+8,0.9,c)
    elif ic is laptop: ic(74,yy+20,0.8,c)
    else: ic(78,yy+12,0.75,c)
    fn=font(F_BOLD,25); d.text((bx0,yy),name,font=fn,fill=WH)
    d.text((bx0+d.textlength(name,font=fn)+12,yy+3),'· '+when,font=font(F_MED,22),fill=GR)
    d.rounded_rectangle([bx0,yy+38,bx1,yy+68],15,fill=(16,38,70))
    w=(bx1-bx0)*v/70; d.rounded_rectangle([bx0,yy+38,bx0+w,yy+68],15,fill=c)
    lab=('+'+(f'{v:.1f}'.replace('.',',') if v%1 else str(int(v)))+'%')
    d.text((bx0+w+14,yy+30),lab,font=font(F_BLACK,36),fill=c)
    yy+=78
# Indonesia cards
y1=y0+456; d.text((60,y1),'KENAIKAN YANG TERASA',font=font(F_BLACK,26),fill=Y)
cards=[(laptop,'LAPTOP','Rp2–4 juta','naik di ITC Kuningan','(April 2026)'),
       (tablet,'iPAD','Rp0,5–2 juta','naik per model','(Juni 2026)'),
       (phone,'HP','10–30%','naik di semua lini','vendor besar (IDC)')]
cw=(W-80-2*20)/3; y2=y1+44
for i,(ic,t,big,s1,s2) in enumerate(cards):
    x=40+i*(cw+20)
    d.rounded_rectangle([x,y2,x+cw,y2+212],22,outline=N3,width=3)
    if ic is laptop: ic(x+24,y2+26,0.62,Y)
    elif ic is tablet: ic(x+30,y2+20,0.55,Y)
    else: ic(x+34,y2+20,0.58,Y)
    d.text((x+88,y2+30),t,font=font(F_BLACK,26),fill=WH)
    d.text((x+24,y2+84),big,font=font(F_BLACK,40),fill=Y)
    d.text((x+24,y2+138),s1,font=font(F_MED,22),fill=WH)
    d.text((x+24,y2+166),s2,font=font(F_MED,22),fill=GR)
fs2=font(F_MED,19); t2='Sumber: IDC (via The Register, CNN Indonesia), CNBC Indonesia, Bisnis.com'
d.text(((W-d.textlength(t2,font=fs2))/2,H-88),t2,font=fs2,fill=GR)
ft=font(F_SEMI,30); t='Barudak, masih kuat ganti HP tahun depan?'
d.text(((W-d.textlength(t,font=ft))/2,H-56),t,font=ft,fill=WH)
im.save('posts/2026-12-04-elektronik/slide-01.jpg',quality=92); print('ok',y2+212)
