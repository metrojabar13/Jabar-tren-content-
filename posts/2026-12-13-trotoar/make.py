import sys; sys.path.insert(0,'generator')
from render import font, F_BLACK, F_BOLD, F_MED, F_SEMI, logo
from PIL import Image, ImageDraw, ImageOps
W,H=1080,1350; NAVY=(11,31,58); N2=(20,46,84); N3=(35,64,107); Y=(255,199,44); WH=(244,246,250)
GR=(150,165,190); RED=(255,110,95); GRN=(70,200,140)
D='posts/2026-12-13-trotoar/'; N=5
def ph(name,w,h,cy=0.5):
    im=Image.open(D+name).convert('RGB')
    return ImageOps.fit(im,(w,h),Image.LANCZOS,centering=(0.5,cy))
def grad(im,y0,y1,up=False):
    h=y1-y0; m=Image.new('L',(1,h))
    for y in range(h): m.putpixel((0,y),int(255*((1-y/h) if up else y/h)**1.4))
    im.paste(Image.new('RGB',(W,h),NAVY),(0,y0),m.resize((W,h)))
def head(im,d,tag,n):
    lg=logo(88); im.paste(lg,(56,48),lg)
    f=font(F_BLACK,24); tw=d.textlength(tag,font=f)
    d.rounded_rectangle([W-80-tw,58,W-40,106],24,fill=Y); d.text((W-60-tw,69),tag,font=f,fill=NAVY)
    if n:
        fp=font(F_SEMI,22); t=f'{n}/{N}'; d.text((W-60-d.textlength(t,font=fp),H-60),t,font=fp,fill=GR)
def wrap(d,text,f,maxw):
    out=[];line=''
    for w in text.split():
        t=(line+' '+w).strip()
        if d.textlength(t,font=f)<=maxw: line=t
        else: out.append(line); line=w
    out.append(line); return out
def para(d,x,y,text,f,c,maxw=W-140,lh=None):
    lh=lh or int(f.size*1.32)
    for l in wrap(d,text,f,maxw): d.text((x,y),l,font=f,fill=c); y+=lh
    return y
def pill(d,x,y,t,bg,fg):
    f=font(F_BLACK,24); tw=d.textlength(t,font=f)
    d.rounded_rectangle([x,y,x+tw+40,y+46],23,fill=bg); d.text((x+20,y+10),t,font=f,fill=fg)
def foot(d,t):
    d.text((60,H-60),t,font=font(F_MED,19),fill=GR)
CRED='Foto: Istimewa / warganet via Threads'

# 1 cover: split
im=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(im)
im.paste(ph('tengah.jpg',538,820,0.55),(0,0)); im.paste(ph('pinggir-2.jpg',538,820,0.55),(542,0))
grad(im,0,200,up=True); grad(im,560,820)
d=ImageDraw.Draw(im); head(im,d,'BANDUNG',0)
pill(d,40,600,'TENGAH KOTA',GRN,NAVY); pill(d,582,600,'PINGGIRAN',RED,NAVY)
y=840
d.text((56,y),'Trotoar Bandung:',font=font(F_BLACK,74),fill=WH); y+=88
d.text((56,y),'Dua Wajah,',font=font(F_BLACK,74),fill=Y); y+=88
d.text((56,y),'Satu Kota',font=font(F_BLACK,74),fill=Y); y+=110
y=para(d,56,y,'Di pusat kota ada kursi taman dan ubin rapi. Di pinggiran, warga melangkah di ubin retak dan puing.',font(F_MED,30),(205,215,232),maxw=W-120)
d.text((56,H-110),'Geser untuk lihat bedanya & biayanya →',font=font(F_BOLD,26),fill=Y)
foot(d,CRED); im.save(D+'slide-01.jpg',quality=92)

# 2 tengah kota
im=Image.new('RGB',(W,H),NAVY); im.paste(ph('tengah.jpg',W,700,0.6),(0,0)); grad(im,0,180,up=True); grad(im,500,700)
d=ImageDraw.Draw(im); head(im,d,'TENGAH KOTA',2); pill(d,56,640,'YANG TERLIHAT',GRN,NAVY)
y=715; d.text((56,y),'Rapi, lebar, nyaman',font=font(F_BLACK,58),fill=WH); y+=88
for t in ['Ubin rata dan lebar, cukup untuk dua sampai tiga orang berjalan berdampingan','Guiding block untuk tunanetra utuh dan tersambung','Ada kursi, meja, lampu taman, dan bola beton pembatas','Pohon rindang dengan bedeng tanaman yang tertata']:
    d.ellipse([60,y+12,78,y+30],fill=GRN); y=para(d,100,y,t,font(F_MED,30),WH,maxw=W-160)+18
d.rounded_rectangle([40,y+20,W-40,y+170],22,fill=N2)
para(d,72,y+44,'Kawasan pusat kota juga jadi sasaran utama proyek beautifikasi 17 ruas jalan Pemkot Bandung tahun 2026.',font(F_BOLD,28),Y,maxw=W-150,lh=38)
foot(d,CRED); im.save(D+'slide-02.jpg',quality=92)

# 3 pinggiran grid
im=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(im); head(im,d,'PINGGIRAN',3)
d.text((56,140),'Retak, terangkat, terbongkar',font=font(F_BLACK,50),fill=WH)
pw=(W-40*2-20*2)//3; items=[('pinggir-1.jpg','Ubin retak, guiding block terkelupas, motor parkir di jalur pejalan kaki'),('pinggir-2.jpg','Ubin terangkat akar pohon, permukaan naik-turun'),('pinggir-3.jpg','Trotoar terbongkar, puing menumpuk, saluran terbuka')]
for i,(f,t) in enumerate(items):
    x=40+i*(pw+20); p=ph(f,pw,620,0.6); m=Image.new('L',(pw,620),0); ImageDraw.Draw(m).rounded_rectangle([0,0,pw,620],22,fill=255); im.paste(p,(x,230),m)
    d.ellipse([x+14,244,x+60,290],fill=RED); s=str(i+1); fn=font(F_BLACK,28); d.text((x+37-d.textlength(s,font=fn)/2,249),s,font=fn,fill=NAVY)
    para(d,x+4,872,t,font(F_SEMI,25),WH,maxw=pw-8,lh=33)
d.rounded_rectangle([40,1000,W-40,1100],22,fill=N2)
para(d,72,1016,'Liputan BandungBergerak: trotoar di kawasan pinggir seperti Ujung Berung dan Panyileukan jarang tersentuh perbaikan.',font(F_SEMI,25),WH,maxw=W-150,lh=33)
d.rounded_rectangle([40,1120,W-40,1250],22,fill=N3)
para(d,72,1144,'Bahaya terbesar dirasakan lansia, pengguna kursi roda, dan tunanetra yang mengandalkan guiding block.',font(F_BOLD,28),Y,maxw=W-150,lh=38)
foot(d,CRED+' | BandungBergerak'); im.save(D+'slide-03.jpg',quality=92)

# 4 biaya
im=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(im); head(im,d,'ANGGARAN',4)
d.text((56,150),'Berapa biaya trotoar',font=font(F_BLACK,56),fill=WH); d.text((56,218),'Kota Bandung?',font=font(F_BLACK,56),fill=Y)
cards=[('Rp11,9 M','Total tender pembangunan & rehabilitasi trotoar sepanjang 2024','BandungBergerak'),
       ('Rp40 M+','Alokasi penataan trotoar 2024 tercatat di SIRUP','Jabar Ekspres'),
       ('20 paket','Proyek trotoar 2026 s.d. 30 Sep: 9 rehabilitasi (1,9 km) + 11 pembangunan (2,4 km)','DSDABM via Inilah Koran'),
       ('Rp201 jt','Contoh pagu 1 paket: Rehabilitasi Trotoar Jl. Gudang Utara, APBD 2026','LPSE Kota Bandung')]
y=320
for big,t,s in cards:
    d.rounded_rectangle([40,y,W-40,y+170],24,fill=N2)
    d.text((72,y+24),big,font=font(F_BLACK,56),fill=Y)
    yy=para(d,400,y+28,t,font(F_SEMI,26),WH,maxw=W-460,lh=33)
    d.text((400,y+128),s,font=font(F_MED,20),fill=GR); y+=188
para(d,56,y+8,'Anggaran infrastruktur jalan 2026 sekitar Rp300 miliar, tapi porsi khusus trotoar belum diumumkan ke publik.',font(F_MED,26),(205,215,232),maxw=W-120,lh=34)
foot(d,'Sumber: BandungBergerak, Jabar Ekspres, Inilah Koran, LPSE, IDN Times'); im.save(D+'slide-04.jpg',quality=92)

# 5 kritis
im=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(im); head(im,d,'CATATAN KRITIS',5)
d.text((56,150),'Yang harus dijawab',font=font(F_BLACK,58),fill=WH); d.text((56,222),'Pemkot Bandung',font=font(F_BLACK,58),fill=Y)
pts=[('Pemerataan','Proyek 2026 banyak menyasar beautifikasi 17 ruas jalan. Kapan giliran trotoar di pinggiran?'),
     ('Transparansi','Berapa total anggaran trotoar 2026? Rinciannya tersebar per paket di LPSE, belum ada ringkasan terbuka.'),
     ('Kualitas','Januari 2026, media menyorot trotoar miliaran rupiah yang baru setahun sudah rusak. Siapa yang mengawasi?'),
     ('Peringkat vs kenyataan','Bandung peringkat 42 kota ramah pejalan kaki dunia (How Walkable 2026), tapi warga pinggiran belum merasakannya.')]
y=330
for k,t in pts:
    d.rounded_rectangle([40,y,W-40,y+188],24,fill=N2); d.rectangle([40,y+24,48,y+164],fill=Y)
    d.text((76,y+22),k,font=font(F_BLACK,32),fill=Y); para(d,76,y+68,t,font(F_MED,27),WH,maxw=W-150,lh=35); y+=204
d.text((56,y+10),'Trotoar di dekat rumahmu gimana, Barudak?',font=font(F_BOLD,28),fill=WH)
foot(d,'Sumber: DSDABM, PRFM News, Harian Lentera Indonesia, detikJabar'); im.save(D+'slide-05.jpg',quality=92)
print('ok')
