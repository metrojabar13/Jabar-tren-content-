import sys; sys.path.insert(0,'generator')
from render import font, F_BLACK, F_BOLD, F_MED, F_SEMI, logo
from PIL import Image, ImageDraw
W,H=1080,1350; NAVY=(11,31,58); N2=(20,46,84); N3=(35,64,107); Y=(255,199,44); WH=(244,246,250)
GR=(150,165,190); SKY=(120,170,235); RED=(255,110,95); GRN=(70,200,140)
OUT='posts/2026-12-07-ekonomi/'
def base(tag, n):
    im=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(im)
    for r in range(520,0,-8):
        a=int(24*(1-r/520)); c=tuple(min(255,NAVY[i]+a*(1 if i<2 else 2)) for i in range(3))
        d.ellipse([W/2-r*1.3,280-r,W/2+r*1.3,280+r],fill=c)
    lg=logo(88); im.paste(lg,(60,52),lg)
    f=font(F_BLACK,24); tw=d.textlength(tag,font=f)
    d.rounded_rectangle([W-80-tw,62,W-40,110],24,fill=Y); d.text((W-60-tw,73),tag,font=f,fill=NAVY)
    if n: 
        fp=font(F_SEMI,22); t=f'{n}/6'; d.text((W-60-d.textlength(t,font=fp),H-64),t,font=fp,fill=GR)
    return im,d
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
def src(d,t):
    f=font(F_MED,19); d.text((60,H-64),t,font=f,fill=GR)
def card(d,y,h,outline=False):
    if outline: d.rounded_rectangle([40,y,W-40,y+h],26,outline=N3,width=3)
    else: d.rounded_rectangle([40,y,W-40,y+h],26,fill=N2)
def num_label(d, n, title, y=170):
    d.ellipse([60,y,124,y+64],fill=Y); f=font(F_BLACK,38); t=str(n)
    d.text((92-d.textlength(t,font=f)/2,y+8),t,font=f,fill=NAVY)
    return para(d,146,y+2,title,font(F_BLACK,48),WH,maxw=W-200,lh=60)

# 1 cover
im,d=base('EKONOMI JABAR',0)
d.text((60,200),'KATA DATA:',font=font(F_BLACK,40),fill=SKY)
d.text((60,250),'Ekonomi Jabar',font=font(F_BLACK,86),fill=WH)
d.text((60,346),'tumbuh 5,89%',font=font(F_BLACK,86),fill=GRN)
d.text((60,500),'KATA DOMPET:',font=font(F_BLACK,40),fill=RED)
d.text((60,550),'Kok hidup',font=font(F_BLACK,86),fill=WH)
d.text((60,646),'makin berat?',font=font(F_BLACK,86),fill=Y)
card(d,800,300)
y=para(d,80,830,'Rilis BPS Jabar membuat ekonomi terlihat baik-baik saja. Padahal angka rata-rata bisa menutupi warga yang makin terjepit.',font(F_SEMI,36),WH,maxw=W-160,lh=50)
d.text((80,1040),'Ini 4 hal yang tak terlihat di rilis BPS  →',font=font(F_BLACK,32),fill=Y)
src(d,'Data: BPS Jabar (rilis Nov–Des 2026)')
im.save(OUT+'slide-01.jpg',quality=92)

# 2 kata BPS
im,d=base('KATA BPS JABAR',2)
para(d,60,170,'Versi rilis BPS: semua tampak baik',font(F_BLACK,52),WH)
stats=[('Pertumbuhan ekonomi','5,89%','Triwulan III 2026, di atas nasional (5,47%)',GRN),
       ('Inflasi tahunan','2,65%','November 2026. Bulanannya malah deflasi 0,09%',SKY),
       ('Pengangguran terbuka','6,67%','Agustus 2026, turun dari 6,77%',SKY),
       ('Konsumsi rumah tangga','+5,93%','Triwulan III 2026',GRN)]
y=280
for lab,val,sub,c in stats:
    card(d,y,200)
    d.text((80,y+28),lab.upper(),font=font(F_BLACK,26),fill=Y)
    d.text((80,y+66),val,font=font(F_BLACK,78),fill=c)
    para(d,80+d.textlength(val,font=font(F_BLACK,78))+30,y+80,sub,font(F_MED,27),WH,maxw=W-200-d.textlength(val,font=font(F_BLACK,78))-30,lh=36)
    y+=222
src(d,'Sumber: BPS Jabar via detikJabar, kumparan, Pikiran Rakyat, Pojoksatu')
im.save(OUT+'slide-02.jpg',quality=92)

# 3 inflasi rata-rata
im,d=base('ALASAN 1',3)
y=num_label(d,1,'Inflasi itu rata-rata ratusan barang')
y=para(d,60,y+24,'Inflasi 2,65% adalah rata-rata kenaikan harga ratusan barang dan jasa. Padahal yang paling sering kita beli justru yang naik:',font(F_MED,32),WH,lh=44)
card(d,y+34,360); yy=y+66
d.text((80,yy),'PENYUMBANG UTAMA INFLASI TAHUNAN JABAR',font=font(F_BLACK,25),fill=Y); yy+=52
items=['Bensin','Beras','Emas perhiasan','Cabai rawit','Minyak goreng']
for i,it in enumerate(items):
    x=80+(i%2)*470; r=yy+(i//2)*82
    d.rounded_rectangle([x,r,x+430,r+56],28,fill=(16,38,70))
    d.text((x+24,r+10),'▲  '+it,font=font(F_BOLD,30),fill=RED if it!='Emas perhiasan' else WH)
y=y+440
card(d,y,280,outline=True)
d.text((80,y+26),'DEFLASI ≠ MURAH LAGI',font=font(F_BLACK,30),fill=Y)
para(d,80,y+74,'Deflasi 0,09% artinya harga turun sedikit dari bulan lalu, terutama telur & ayam. Dibanding setahun lalu, harga tetap lebih mahal.',font(F_MED,30),WH,maxw=W-160,lh=42)
src(d,'Sumber: BPS Jabar via Warta Ekonomi, Pikiran Rakyat (Nov 2026)')
im.save(OUT+'slide-03.jpg',quality=92)

# 4 pertumbuhan tidak merata
im,d=base('ALASAN 2',4)
y=num_label(d,2,'Ekonomi tumbuh, tapi tidak merata')
y=para(d,60,y+24,'Angka 5,89% adalah total. Yang tumbuh paling kencang belum tentu sektor tempat kebanyakan warga bekerja.',font(F_MED,32),WH,lh=44)
card(d,y+30,560); yy=y+62
d.text((80,yy),'PERTUMBUHAN TRIWULAN III 2026',font=font(F_BLACK,25),fill=Y); yy+=56
rows=[('Belanja pemerintah',28.34,GRN),('Akomodasi & makan minum',14.54,GRN),('Konstruksi',9.10,SKY),('Konsumsi rumah tangga',5.93,SKY),('Industri pengolahan',4.98,SKY)]
bx0,bx1=80,W-200
for lab,v,c in rows:
    d.text((bx0,yy),lab,font=font(F_BOLD,29),fill=WH)
    d.rounded_rectangle([bx0,yy+40,bx1,yy+62],11,fill=(16,38,70))
    w=(bx1-bx0)*v/30; d.rounded_rectangle([bx0,yy+40,bx0+w,yy+62],11,fill=c)
    d.text((bx0+w+14,yy+30),f'{v:.2f}%'.replace('.',','),font=font(F_BLACK,32),fill=c)
    yy+=96
y=y+640
para(d,60,y,'"Data PDB hanya mencerminkan rata-rata, bukan pengalaman individu di setiap sektor."',font(F_SEMI,30),Y,lh=42)
d.text((60,y+92),'— Rahma Gafmi, pengamat Universitas Airlangga',font=font(F_MED,24),fill=GR)
src(d,'Sumber: BPS Jabar via kumparan, Pojoksatu; Beritasatu')
im.save(OUT+'slide-04.jpg',quality=92)

# 5 persen vs orang
im,d=base('ALASAN 3',5)
y=num_label(d,3,'Persen turun, orangnya belum tentu berkurang')
y+=50
card(d,y,250)
d.text((80,y+28),'PENGANGGURAN JABAR VS NASIONAL',font=font(F_BLACK,25),fill=Y)
d.text((80,y+78),'6,67%',font=font(F_BLACK,90),fill=RED)
d.text((420,y+78),'4,75%',font=font(F_BLACK,90),fill=GR)
d.text((80,y+186),'Jawa Barat',font=font(F_SEMI,26),fill=WH); d.text((420,y+186),'Nasional',font=font(F_SEMI,26),fill=WH)
d.text((700,y+96),'Agustus 2026',font=font(F_MED,26),fill=GR)
y+=300
card(d,y,260)
d.text((80,y+28),'MEI 2026',font=font(F_BLACK,25),fill=Y)
para(d,80,y+72,'Tingkat pengangguran turun ke 6,61%, tapi jumlah penganggur justru bertambah ±6 ribu orang jadi 1,79 juta.',font(F_SEMI,32),WH,maxw=W-160,lh=44)
y+=300
card(d,y,200,outline=True)
para(d,80,y+30,'Catatan: BPS menghitung orang "bekerja" bila bekerja minimal 1 jam seminggu. Masih ada 7,97% warga yang setengah menganggur.',font(F_MED,30),WH,maxw=W-160,lh=42)
src(d,'Sumber: BPS via detikJabar, Tribun Jabar, Fortune IDN, Katadata, GoodStats')
im.save(OUT+'slide-05.jpg',quality=92)

# 6 daya beli + kesimpulan
im,d=base('ALASAN 4',6)
y=num_label(d,4,'Daya beli = harga dibanding penghasilan')
y=para(d,60,y+40,'Harga yang berhenti naik belum berarti hidup lebih ringan. Kalau gaji tidak ikut naik, dompet tetap terasa tipis.',font(F_MED,32),WH,lh=44)
y+=50
para(d,60,y,'"Daya beli melemah ketika pendapatan kehilangan kemampuan membeli, bukan ketika harga turun."',font(F_SEMI,30),Y,lh=42)
d.text((60,y+134),'— Syafruddin Karimi, ekonom Universitas Andalas',font=font(F_MED,24),fill=GR)
y+=230
card(d,y,380)
d.text((80,y+28),'YANG HARUS DIKRITISI',font=font(F_BLACK,32),fill=Y)
para(d,80,y+78,'Rilis BPS menonjolkan angka rata-rata yang tampak bagus. Rilisnya juga perlu menyorot harga sembako, jumlah orang menganggur, dan kondisi warga berpenghasilan rendah. Pemerintah jangan klaim berhasil hanya dari rata-rata.',font(F_SEMI,31),WH,maxw=W-160,lh=44)
f=font(F_SEMI,32); t='Barudak, ekonomi versi dompet kalian gimana?'
d.text(((W-d.textlength(t,font=f))/2,H-150),t,font=f,fill=WH)
src(d,'Sumber: CNN Indonesia, Koran Manado (Nov 2026)')
im.save(OUT+'slide-06.jpg',quality=92)
print('ok')
