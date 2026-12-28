# Konsep Dashboard Jambi Inklusif

## 1. Masalah yang dijawab

Rata-rata Jambi tampak baik: kemiskinan 6,67% (Maret 2026), di bawah angka nasional 8,07%. Rata-rata itu menutupi
tiga hal yang perlu diketahui pengambil keputusan:

1. **Wilayah kaya tidak otomatis sejahtera.** Tanjab Barat dan Tanjab Timur punya PDRB per kapita tertinggi
   (Rp182 juta dan Rp128 juta) sekaligus kemiskinan tertinggi (9,03% dan 9,46%).
2. **Kemiskinan Jambi ada di kota.** Perkotaan 9,07%, perdesaan 5,45%, kebalikan dari pola nasional (6,34% dan 10,67%).
3. **Ekonominya bertumpu pada komoditas.** Pertanian dan pertambangan 47,3% PDRB (2024), sehingga harga dunia ikut
   menentukan kesejahteraan.

Dashboard pemerintah umumnya menampilkan capaian per program atau tabel per indikator. Dashboard ini menghubungkan
antar-indikator, membandingkan wilayah, dan memberi alat uji skenario.

## 2. Pengguna dan keputusan

| Pengguna | Pertanyaan | Halaman |
|---|---|---|
| Perencana daerah | Wilayah mana yang didahulukan, dan apakah urutannya kokoh? | Kerentanan, Profil Wilayah |
| Pengambil kebijakan | Kapan target tercapai bila laju dipercepat? | Kemiskinan, Simulasi |
| Dinas ekonomi dan pertanian | Seberapa rentan daerah terhadap harga komoditas? | Komoditas, Simulasi |
| Masyarakat dan peneliti | Bagaimana posisi daerah saya, dan dari mana angkanya? | Ringkasan, Data |

## 3. Indikator utama

| Tema | Indikator | Alasan |
|---|---|---|
| Kemiskinan | P0, P1, P2, jumlah miskin, garis kemiskinan | Jumlah dan kedalaman |
| Ketimpangan | Gini, Indeks Williamson | Antarwarga dan antarwilayah |
| Manusia | IPM dan komponennya | Modal masa depan |
| Kerja dan upah | TPT, TPAK, UMK, daya tanggung UMK | Apakah kerja cukup untuk hidup |
| Ekonomi | PDRB, pertumbuhan, investasi, wisata | Sumber pertumbuhan |
| Komoditas | NTP, ekspor, struktur PDRB | Risiko khas Jambi |

## 4. Kebaruan

- **Uji ketahanan indeks.** Peringkat kerentanan dihitung ulang dengan 500 bobot acak. Sarolangun masuk tiga besar
  pada 98% percobaan, jadi prioritasnya tidak bergantung pada selera pembobotan.
- **Tipologi Klassen dan Indeks Williamson** untuk membaca kesenjangan antarwilayah. Williamson turun dari 0,514
  (2015) ke 0,436 (2025), tetapi berhenti membaik sekitar 2023.
- **Daya tanggung UMK**: UMK dibagi garis kemiskinan per kapita. Kota Jambi punya upah tertinggi, tetapi rasio
  terendah (4,50 kali).
- **Uji guncangan komoditas**: dampak langsung penurunan nilai tambah sektor terhadap PDRB.
- **Peringatan dini** dan **temuan otomatis** yang dihitung dari data.
- **Rapor wilayah** yang bisa diunduh dan dicetak.

## 5. Metode

- **Proyeksi**: regresi linear data semesteran sejak Maret 2021, interval prediksi 80%. Hasil 2029 sekitar 6,0%.
- **Indeks Kerentanan Wilayah**: normalisasi min-max lima dimensi (kemiskinan, pengangguran, defisit IPM, upah
  rendah, penurunan lambat), lalu rata-rata tertimbang. Bobot bawaan 3-1-1-1-1.
- **Tipologi Klassen**: PDRB per kapita terbaru dan rata-rata pertumbuhan tiga tahun, dibanding angka provinsi.
- **Indeks Williamson**: koefisien variasi PDRB per kapita harga konstan, tertimbang penduduk.
- **Uji guncangan**: porsi sektor dikali perubahan nilai tambah, tanpa efek berantai.

## 6. Batasan

- Pengangguran kabupaten/kota terakhir Agustus 2025; angka provinsi sudah Agustus 2026.
- Tabel ekspor per komoditas dan investasi berhenti di 2023, struktur PDRB di 2024.
- UMK berasal dari media yang mengutip penetapan pemerintah, bukan dari API BPS.
- Garis 5% adalah batas atas sasaran nasional RPJMN 2025–2029 (4,5–5%), bukan target resmi Jambi.
- Zona barat, tengah, dan timur dibuat untuk dashboard ini, bukan klasifikasi BPS.
- Dengan 11 wilayah, korelasi hanya deskriptif. Tingginya PDRB dan kemiskinan di pesisir tidak membuktikan sebab-akibat.
- Hunian hotel Oktober 2026 dikeluarkan karena tabel BPS memuat 5,35%, kemungkinan salah letak koma.
