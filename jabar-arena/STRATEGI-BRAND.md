# @jabar_arena: Strategi Brand & Positioning v1

Logo final: `jabar-arena/brand/final/`. Template: `brand/template-single.html` (Kartu Angka) dan `brand/template-jadwal.html` (Kartu Jadwal WIB + Indeks Begadang), contoh di `final/template-*.png`. Board `brand-board`, `logo-v2` s.d. `logo-v6`, `font-v1` hanya arsip proses.

---

## Prinsip utama: DATA & ANALISIS SAJA

Jabar Arena **tidak** membuat konten highlight, cuplikan gol, rekap momen, atau berita cepat. Semua konten (single post, carousel, reel) harus menjawab satu pertanyaan analisis dengan angka.
Tes sebelum posting: *"Apa angka/insight di sini yang tidak bisa didapat dari nonton highlight?"* Kalau tidak ada, jangan diposting.

## 0. Cakupan: dunia, dengan rasa Jabar

Nama tetap **Jabar Arena**, tapi liputan mencakup **Liga Inggris, Serie A, Liga Champions, La Liga, Bundesliga, Liga Europa, timnas, Liga 1, dan olahraga Jabar lintas cabang.**
"Jabar" artinya **dari mana kita melihat**, bukan batas yang kita liput: bahasa tongkrongan Bandung, jam tayang WIB, budaya nobar, plus porsi khusus olahraga Jabar yang nggak digarap akun lain.

Analogi buat followers: *"Arena-nya dunia, tribunnya di Jabar."*

**Porsi liputan:**
| Kompetisi | Porsi | Alasan |
|---|---|---|
| Liga Inggris | 30% | Penonton terbesar di Indonesia, mesin pertumbuhan followers |
| Liga Champions & Eropa | 20% | Selasa–Kamis jadi konten "laga besar" |
| Serie A, La Liga, liga lain | 15% | Pembeda: akun lain jarang bahas Serie A pakai data |
| Liga 1 & timnas | 15% | Persib & tim Jabar, timnas di kualifikasi/turnamen |
| Olahraga Jabar lintas cabang | 10% | Ciri khas yang nggak bisa ditiru akun nasional |
| Alat olahraga | 10% | Pilar rekomendasi |

## 1. Celah pasar: apa yang belum diisi akun olahraga lain

| Yang sudah banyak | Yang masih kosong (ini lahan kita) |
|---|---|
| Berita cepat & hype, skor langsung dicomot dari sumber lain | **Penjelasan kenapa** skornya begitu, pakai angka |
| Akun fans satu klub, isinya bias | **Analis netral** yang berani bilang tim kesayangan main jelek, dengan data |
| Akun bola Eropa terjemahan, rasa "akun luar negeri" | **Analisis Eropa dengan rasa lokal**: jam WIB, bahasa tongkrongan, "laga ini layak begadang nggak?" |
| Jadwal pakai jam Eropa atau tersebar | **Kartu jadwal WIB** semua liga top + Liga 1 dalam satu tempat, plus "Indeks Begadang" |
| Hanya liga top | **Olahraga Jawa Barat lintas cabang**: voli, basket, bulu tangkis, futsal, atlet Jabar di PON & SEA Games |
| Prediksi skor yang ujungnya nyerempet judi online | **Prediksi berbasis data + rapor prediksi terbuka**, tegas anti-judol |
| Review alat olahraga hasil endorse, harga Jakarta | **Rekomendasi alat jujur per budget**, termasuk merek lokal Jabar (sepatu Cibaduyut, apparel Bandung) |
| Jadwal tersebar di banyak akun | **Satu jadwal mingguan** semua tim & atlet Jabar dalam satu kartu |

## 2. Positioning

> **Jabar Arena adalah analis olahraga dunia dari tribun Jawa Barat: netral, bersumber, data dulu baru debat.**

- **Untuk siapa:** penggemar bola dan olahraga 18–34 tahun (inti: warga Jabar, tapi terbuka untuk seluruh Indonesia) yang begadang nonton Liga Inggris/Champions, aktif debat di kolom komentar, tapi capek dengan akun yang isinya cuma hype.
- **Janji:** setiap postingan punya minimal satu angka yang belum kamu tahu, dan sumbernya jelas.
- **Beda dari yang lain:** satu-satunya akun yang (1) mengumumkan rapor prediksinya sendiri, (2) membahas liga top Eropa sekaligus olahraga Jabar lintas cabang, (3) bikin semua jadwal dalam WIB dengan Indeks Begadang, (4) merekomendasikan alat tanpa endorse terselubung.

### Fitur khas (signature)
- **Indeks Begadang (1–5 🌙):** skor tiap laga dini hari berdasarkan data (form, head-to-head, rata-rata gol, taruhan gengsi). "Layak begadang atau tidur aja?" Ini bisa jadi konten yang paling sering dibagikan.
- **Rapor Prediksi:** persentase prediksi benar/salah per liga, update bulanan.
- **Bandingkan Jabar:** sesekali bandingkan statistik liga top dengan Liga 1/Persib dengan adil ("Jarak lari rata-rata pemain EPL vs Liga 1").
- **Tagline utama:** *Data dulu, baru debat.*
- **Tagline cadangan:** *Baca ulang pertandingannya.* · *Angka nggak pernah baper.*

### Kepribadian (brand voice)
- **Analis tongkrongan**: pintar tapi nggak sok. Bahasa Indonesia santai, boleh selipan Sunda ringan ("Barudak", "atuh", "mantap pisan") maksimal 1–2 kata per caption.
- **Tegas tapi adil**: kritik performa, bukan orang. Nggak pernah menghina pemain, wasit, atau suporter tim lain.
- **Jujur soal salah**: kalau prediksi meleset, kita posting sendiri. Ini senjata kepercayaan paling kuat.

## 3. Identitas visual

### Logo FINAL: Radar "Simpul Data" + Barlow Condensed
File siap pakai di `brand/final/` (SVG vektor + PNG). Dibangun ulang dengan `brand/build-final.js`.
- **Ikon:** radar segi enam dengan jaring titik-titik; sudut radar berupa simpul putih, satu simpul kuning besar = statistik paling menonjol.
- **Wordmark:** `JABAR` putih + `ARENA` kuning + titik putih, huruf **Barlow Condensed Black Italic**, kapital.
- **File:**
  - `foto-profil-ikon.png`: foto profil Instagram (ikon saja, paling jelas di ukuran kecil)
  - `foto-profil-lengkap.png`: ikon + nama, untuk header/kanal lain
  - `logo-horizontal.png/.svg`: ikon + nama bertumpuk, latar transparan
  - `watermark.png`: pojok slide berlatar gelap · `watermark-latar-terang.png`: untuk latar terang
  - `ikon-radar.png`: ikon highlight, stiker, animasi
- **Satu keluarga dengan Jabar Tren:** warna sama & titik di akhir nama sama; ikon & huruf beda.
- **Aturan bentuk radar:** jangan pernah simetris selang-seling (bisa membentuk bintang enam sudut).

### Warna (mengikuti Jabar Tren)
| Nama | HEX | Porsi | Fungsi |
|---|---|---|---|
| Navy | `#0B1F3A` | 60% | Latar utama |
| Navy 2 | `#142E54` | 20% | Panel, kartu, tabel |
| Putih | `#FFFFFF` | 12% | Teks utama |
| Kuning | `#FFC72C` | 6% | **Hanya** angka kunci, label kategori, zona panas |
| Abu Biru | `#8FA0B8` | – | Sumber, catatan kecil |
| Merah Bata | `#FF6B4A` | 2% | Kejutan, kekalahan, rekor negatif (pakai sedikit) |

### Tipografi
- Logo, judul, label kategori, skor & angka besar: **Barlow Condensed Black Italic** (gratis, OFL)
- Label tabel/bar: **Barlow Condensed Bold**
- Isi, caption di slide, sumber: **Inter** Regular/Medium (enak dibaca)
- File font: `brand/fonts/`

### Aturan desain
1. Satu slide = satu angka besar + satu kalimat. Grafik hanya pendukung.
2. Label kategori pill kuning di kiri atas: `ANGKA PEKAN INI`, `JADWAL`, `HASIL`, `PREDIKSI`, `UJI ALAT`, `RAPOR`.
3. **Baris sumber + logo wajib di setiap slide bawah.**
4. Feed 4:5 (1080×1350), Reels/Story 9:16 (1080×1920).
5. Foto pemain hanya dari sumber resmi/berlisensi dengan kredit. Default visual: ilustrasi, siluet, papan taktik, grafik.
6. **Jangan pakai potongan siaran TV** di Reels (rawan takedown hak siar). Reels murni visual data: grafik bergerak, animasi papan taktik, peta tembakan/umpan, dan voice over. Tanpa video pertandingan maupun cuplikan momen.

## 4. Pilar konten

| Pilar | Porsi | Contoh |
|---|---|---|
| **Analisis pertandingan** | 35% | EPL, UCL, Serie A, Liga 1: "3 angka yang menjelaskan kenapa tim X kalah", heatmap serangan, xG sederhana |
| **Jadwal & hasil dalam angka** | 25% | Kartu jadwal WIB + Indeks Begadang; hasil dibaca lewat statistik (xG, tembakan, penguasaan), bukan rekap kejadian |
| **Prediksi & rapor** | 15% | Prediksi berbasis data sebelum laga; rapor prediksi bulanan |
| **Rekomendasi alat** | 15% | Sepatu futsal di bawah Rp500 ribu, raket untuk pemula, uji jujur merek lokal |
| **Data olahraga Jabar** | 10% | Statistik atlet & tim Jabar lintas cabang (voli, basket, bulu tangkis, futsal) |

## 5. Ritme 5 postingan per hari

Dominan single post data (3 dari 5), 1 carousel analisis bercerita, 1 reel analisis bercerita. Tidak ada slot highlight/rekap.

Jam disusun mengikuti jam laga Eropa: laga selesai dini hari WIB, orang bangun langsung cari hasil.

| Jam WIB | Format | Isi |
|---|---|---|
| 06.30 | **Single** | `HASIL DALAM ANGKA`: skor + 3 statistik yang menjelaskan hasil (bukan rekap kejadian) |
| 11.30 | **Single** | `ANGKA PEKAN INI`: satu statistik mengejutkan |
| 15.30 | **Carousel** | Cerita analisis 6–8 slide (lihat kerangka di bawah) |
| 18.30 | **Single** | `JADWAL` + Indeks Begadang malam ini / `PREDIKSI` / `UJI ALAT` |
| 20.30 | **Reel** | Analisis bercerita 30–45 detik: grafik bergerak + papan taktik + voice over |

### Kalender mingguan
| Hari | Tema khusus |
|---|---|
| Senin | **Rapor Pekan**: rating pemain & tim terbaik akhir pekan (EPL, Serie A, Liga 1) |
| Selasa | **Malam Champions**: prediksi + Indeks Begadang laga UCL |
| Rabu | **Hasil UCL** pagi + **Cabang Lain** sore (voli, basket, bulu tangkis Jabar) |
| Kamis | **Uji Alat** + **Tebak Skor Data** untuk akhir pekan (tanpa taruhan) |
| Jumat | **Jadwal Akhir Pekan WIB** semua liga top + Liga 1 dalam satu kartu |
| Sabtu | Hasil dalam angka (Liga 1 sore, EPL malam) |
| Minggu | **Cerita Besar**: carousel/reel paling dalam minggu ini |

### Template single post (dibuat sekali, pakai terus)
1. **Kartu Angka**: 1 angka raksasa + 1 kalimat + grafik batang kecil.
2. **Head-to-Head**: dua tim/pemain, 5 baris statistik, pemenang tiap baris ditandai kuning.
3. **Kartu Jadwal**: tabel tanggal, jam, lawan, venue, siaran.
4. **Kartu Hasil dalam Angka**: skor + xG, tembakan tepat sasaran, penguasaan bola + "Angka yang menentukan: …".
5. **Rapor Pemain**: nilai 1–10, tiga statistik, satu kalimat kesimpulan.
6. **Uji Alat**: foto produk, kisaran harga, 3 kelebihan, 1 kekurangan, "cocok untuk siapa".

### Kerangka carousel bercerita (7 slide)
1. **Hook**: pertanyaan atau angka mengejutkan ("Tim ini menguasai bola 64%, tapi kalah 0-2. Kok bisa?")
2. **Konteks**: situasi sebelum laga
3. **Bukti 1**: angka + grafik
4. **Bukti 2**: angka + grafik
5. **Titik balik dalam data**: perubahan angka setelah pergantian pemain/taktik (misal grafik xG per 15 menit)
6. **Kesimpulan**: satu kalimat yang bisa dikutip
7. **Ajakan**: "Setuju? Debat di komentar, bawa data." + simpan/bagikan

### Kerangka reel bercerita (30–45 detik)
- **Isi visual:** 100% grafik, peta, papan taktik. Tidak ada footage pertandingan.
- **0–3 detik:** hook teks besar + suara ("Ada satu angka yang bikin pelatih ini dipecat.")
- **3–25 detik:** tiga beat cerita, tiap beat satu grafik bergerak
- **25–35 detik:** twist/kesimpulan
- **35–45 detik:** pertanyaan ke penonton + logo
- Selalu ada subtitle (banyak orang nonton tanpa suara).

## 6. Hal kecil yang bikin dipercaya

1. **Rapor Prediksi publik**: highlight khusus berisi persentase prediksi benar/salah, update tiap bulan, termasuk yang meleset.
2. **Sumber di setiap slide.** Nggak ada sumber, nggak diposting.
3. **Label jelas:** `ANALISIS` (opini berbasis data) dibedakan dari `FAKTA` (angka resmi).
4. **Koreksi terbuka:** kalau salah angka, edit caption + Story "Koreksi". Jangan hapus diam-diam.
5. **Anti-judol tertulis di bio.** Tolak semua tawaran endorse situs taruhan. Ini pembeda besar dan bikin aman dibagikan orang tua/sekolah/klub.
6. **Transparansi endorse:** rekomendasi alat yang dibayar wajib label `KERJA SAMA`. Rekomendasi organik ditandai `PILIHAN REDAKSI`.
7. **Netral antarklub:** jatah konten seimbang antara tim-tim Jabar.

## 7. Profil Instagram

Detail lengkap (nama, 2 versi bio, isi tiap highlight): **`PROFIL-IG.md`**. Sampul highlight: `brand/highlight/`.

- **Nama:** `Jabar Arena | Analisis Bola & Data`
- **Bio:** "Data dulu, baru debat. 📊 / Analisis EPL · UCL · Serie A · Liga 1 · olahraga Jabar / Jadwal WIB + Indeks Begadang 🌙 / Netral · bersumber · anti judol"
- **Highlight:** Mulai Sini · Jadwal WIB · Rapor Prediksi · Analisis · Uji Alat · Koreksi · Olahraga Jabar
- **3 post tersemat:**
  1. Perkenalan: "Kenapa Jabar Arena beda" (carousel)
  2. Rapor Prediksi bulan ini
  3. Carousel analisis terbaik (paling banyak disimpan)

## 8. Caption & hashtag

**Rumus caption:** Kalimat pertama = angka/hook (harus utuh sebelum terpotong "… selengkapnya") → 2–4 baris penjelasan → satu pertanyaan → sumber.

Contoh:
> Cuma 1 dari 9 tembakan yang mengarah ke gawang. Itu cerita lengkap laga semalam.
> Tim menguasai bola, tapi semua serangan mentok di sepertiga akhir…
> Menurut kamu, yang salah taktiknya atau eksekusinya?
> Sumber: [nama sumber]

**Hashtag:** 3–5 saja, spesifik: `#JabarArena` (wajib) + 1 tim/cabang + 1 kota + 1 topik (`#AnalisisBola`, `#SepatuFutsal`).

## 9. Rencana 90 hari

| Fase | Fokus | Target |
|---|---|---|
| Hari 1–30 · **Fondasi** | Bangun 6 template, isi 9 post grid pertama dengan konsisten, mulai Rapor Prediksi | 500–1.000 followers, rata-rata simpan > suka × 5% |
| Hari 31–60 · **Komunitas** | Tebak Skor Kamis rutin, balas semua komentar di 1 jam pertama, kolaborasi dengan komunitas futsal/voli/klub kampus Jabar | 2.500 followers, 10% post dapat share > 50 |
| Hari 61–90 · **Otoritas** | Seri besar (misal "Rapor Musim Paruh Pertama"), collab post dengan toko alat olahraga lokal (berlabel), live diskusi pra-laga | 5.000+ followers, mulai dikutip akun lain |

**Metrik yang paling penting:** *simpan* dan *bagikan* (tanda konten bernilai), bukan suka. Komentar debat yang sehat = tanda positioning berhasil.


## Gaya konten: bercanda + isu yang lagi ramai, data tetap fakta

Setiap konten boleh dibuka dengan lelucon yang mengaitkan olahraga dengan isu yang sedang ramai di Jabar/nasional (contoh pertama: "Sejak Gibran mundur, MU nggak pernah menang", `konten/2026-12-03-mu-gibran/`). Aturannya:
1. **Lucunya di pembingkaian, bukan di fakta.** Semua angka, tanggal, dan kejadian harus benar dan punya sumber yang bisa dicek.
2. **Jangan klaim sebab-akibat palsu.** Kalau dua hal cuma kebetulan, katakan kebetulan. Idealnya leluconnya dibalik dengan data (korelasi ≠ sebab-akibat).
3. **Tertawakan situasinya, bukan orangnya.** Tidak menghina tokoh, suku, agama, suporter, atau korban. Tidak memihak politik.
4. **Isu sensitif dilewati:** bencana dengan korban, kriminal, SARA, kesehatan orang.
5. **Label** `ANALISIS · BERCANDA DIKIT` di cover supaya jelas nadanya.
6. **Sumber per slide + `CATATAN.md` per konten** berisi daftar URL dan checklist verifikasi sebelum tayang.

## 10. Yang harus dihindari
- Konten highlight, cuplikan gol, rekap momen, "breaking news" skor. Itu wilayah akun lain.
- Ikut-ikutan berita transfer/rumor tanpa sumber.
- Memakai logo klub atau liga sebagai elemen desain utama (cukup nama tim dalam teks). Berlaku juga untuk logo Premier League, Serie A, dan UEFA.
- Potongan video siaran resmi, termasuk highlight EPL/UCL dan lagu anthem Champions (hak siar & hak cipta musik, rawan takedown).
- Menyalin infografis akun luar negeri. Ambil datanya, desain ulang, cantumkan sumber.
- Kata-kata merendahkan suporter atau daerah lain.
- Prediksi yang menyebut odds/pasaran.
