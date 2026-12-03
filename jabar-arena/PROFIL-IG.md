# Profil Instagram @jabar_arena

## Isian profil

| Kolom | Isi |
|---|---|
| Username | `jabar_arena` |
| Nama (bisa dicari, maks 64) | `Jabar Arena \| Analisis Bola & Data` |
| Foto profil | `brand/final/foto-profil-ikon.png` |
| Kategori | Media/news company (atau "Sports & recreation" kalau ingin dianggap akun olahraga) |
| Tautan | Kosongkan dulu; nanti isi tautan jadwal pekan ini / Linktree |

### Bio (pilih satu, keduanya < 150 karakter)

**Versi A (rekomendasi): 142 karakter**
```
Data dulu, baru debat. 📊
Analisis EPL · UCL · Serie A · Liga 1 · olahraga Jabar
Jadwal WIB + Indeks Begadang 🌙
Netral · bersumber · anti judol
```

**Versi B: 140 karakter**
```
Angka nggak pernah baper. 📊
Analisis bola dunia & olahraga Jabar
Jadwal WIB · Indeks Begadang · Uji Alat
Netral, bersumber, anti judi online
```

Kenapa begini: baris 1 = janji/kepribadian, baris 2 = apa yang diliput (kata kunci liga supaya cocok dengan yang dicari orang), baris 3 = fitur khas, baris 4 = alasan percaya.

## Highlight (urutan dari kiri)

Sampul ada di `brand/highlight/` (PNG 1080×1920, tinggal unggah sebagai story lalu jadikan sampul).
4 highlight pertama paling penting karena itu yang terlihat tanpa menggeser.

| # | Nama highlight | Sampul | Isi story di dalamnya |
|---|---|---|---|
| 1 | **Mulai Sini** | `mulai-sini.png` | 4–5 story perkenalan: siapa Jabar Arena, apa yang diliput, jadwal posting harian, arti Indeks Begadang, sikap anti judol |
| 2 | **Jadwal WIB** | `jadwal-wib.png` | Kartu jadwal pekan ini (hapus yang lama tiap Senin supaya selalu terbaru) |
| 3 | **Rapor Prediksi** | `rapor-prediksi.png` | Rekap bulanan: berapa prediksi benar & salah per liga, termasuk yang meleset. Senjata kepercayaan utama |
| 4 | **Analisis** | `analisis.png` | Potongan analisis terbaik (cover carousel/reel paling banyak disimpan), dengan stiker tautan ke postingannya |
| 5 | **Uji Alat** | `uji-alat.png` | Rekomendasi alat per budget; label `KERJA SAMA` untuk yang berbayar |
| 6 | **Koreksi** | `koreksi.png` | Setiap salah angka/data: apa yang salah, angka yang benar, tanggal koreksi. Jangan dihapus |
| 7 | **Olahraga Jabar** | `olahraga-jabar.png` | Data tim & atlet Jabar lintas cabang (voli, basket, bulu tangkis, futsal, PON) |

Catatan:
- Highlight `Kerja Sama` baru dibuat kalau sudah ada kerja sama berbayar (ikon menyusul).
- Highlight kosong jangan ditampilkan. Isi minimal 2–3 story dulu sebelum dibuat.
- Saat akun baru, 3 yang wajib langsung ada: **Mulai Sini, Jadwal WIB, Rapor Prediksi** (rapor bisa diawali story "Prediksi pertama kami, rapor dibuka akhir bulan").

Sampul dibangun ulang dengan: `cd jabar-arena/brand && node build-highlight.js`

## Isi highlight "Mulai Sini" (sudah jadi)

File: `brand/story-mulai-sini/slide-01.png` s.d. `slide-05.png` (1080×1920). Sumber: `brand/story-mulai-sini.html`.

| Slide | Isi | Stiker yang ditambahkan saat upload |
|---|---|---|
| 01 | Ini Jabar Arena: siapa kami + "Data dulu, baru debat" | – |
| 02 | "Olahraga dunia, dalam angka": liga top Eropa, Liga 1, timnas, olahraga Jabar; tanpa highlight & gosip | Polling: "Paling sering nonton liga apa?" (Inggris / Champions) |
| 03 | Jadwal 5 postingan harian (WIB) | Stiker pengingat/alarm opsional |
| 04 | Indeks Begadang: 1–5 bulan dari form, H2H, rata-rata gol, gengsi | Slider emoji 🌙 "Seberapa sering kamu begadang nonton bola?" |
| 05 | Janji kami: netral, bersumber, rapor terbuka, koreksi terbuka, anti judol | Stiker tautan ke post tersemat "Kenapa Jabar Arena beda" |

Upload urut 01 → 05 sebagai story, lalu masukkan ke highlight **Mulai Sini** dengan sampul `brand/highlight/mulai-sini.png`.
Konten diletakkan di area aman (tidak tertutup nama akun di atas & kolom balas di bawah); stiker taruh di ruang kosong bagian bawah tiap slide.

## Post tersemat #1: "Kenapa Jabar Arena beda" (sudah jadi)

Carousel 7 slide `brand/carousel-kenapa-beda/slide-01.png` s.d. `slide-07.png` (1080×1350), caption di `caption.txt`.
Alur: cover (hook) → 5 pembeda (data dulu, jadwal WIB + Indeks Begadang, rapor prediksi terbuka, netral & bersumber, anti judol + uji alat jujur) → ajakan ikuti/notif/simpan + pertanyaan komentar.
Posting sebagai post pertama, lalu **sematkan (pin)**. Stiker tautan di slide 05 story "Mulai Sini" diarahkan ke post ini.
Catatan: slide 02 (skor 1-0 vs xG) dan slide 04 (bar rapor) berlabel ilustrasi/angka fiktif; biarkan labelnya.
