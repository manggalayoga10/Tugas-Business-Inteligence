# Konsep Dashboard Pembangunan Inklusif D.I. Yogyakarta

Dokumen ini adalah dasar konseptual dashboard di repo ini: kritik atas contoh
"Dashboard Pembangunan" Pemda DIY (idmc.jogjaprov.go.id), rancangan pengguna dan
pertanyaan bisnis, katalog KPI, fitur yang menjadi nilai kebaruan, metode
analitik, dan batasannya.

## 1. Kritik dashboard Pemda DIY (Dashboard Pembangunan, IDMC)

Isi dashboard Pemda: kartu KPI Target Belanja (4,86 T), Realisasi (3,19 T),
Jumlah OPD (98), Serapan (78,1%); grafik target vs realisasi per tahun dan per
bulan; tabel OPD dengan serapan tertinggi/terendah; serapan per bulan; treemap
OPD terbaik; deviasi; aset pemerintah; filter Tahun dan OPD.

| Aspek | Kekuatan | Kelemahan / peluang perbaikan |
|---|---|---|
| Fokus | Jelas untuk monitoring kepatuhan anggaran | Mengukur **input/proses** (uang terserap), bukan **outcome** (apakah warga lebih sejahtera). Serapan 100% tidak berarti kemiskinan turun |
| Granularitas spasial | Per OPD | Tidak ada dimensi **wilayah** (kab/kota). Kesenjangan Kulon Progo/Gunungkidul vs Kota Yogyakarta tidak terlihat |
| Konteks pembanding | Target vs realisasi | Tidak ada pembanding nasional, provinsi lain, atau target RPJMD/SDGs |
| Waktu | Historis | Tidak ada **proyeksi** atau skenario; pengguna tidak tahu "kalau tren berlanjut, kapan target tercapai" |
| Interpretasi | Angka mentah | Tidak ada **narasi/insight** otomatis; pengguna awam harus menafsirkan sendiri |
| Peringatan | Daftar OPD terendah | Tidak ada **sistem peringatan dini** berbasis ambang |
| Integrasi | Data keuangan internal | Tidak menghubungkan belanja dengan indikator BPS (kemiskinan, Gini, IPM, TPT) |
| Transparansi data | – | Tidak ada metadata, sumber, atau tingkat keandalan data |
| Desain | Ringkas | Bilangan "T" tanpa satuan rupiah eksplisit; grafik bulanan Desember turun tajam tanpa penjelasan (data parsial) |

Kesimpulan: dashboard Pemda berguna untuk **akuntabilitas anggaran**, tetapi
belum menjawab pertanyaan strategis "**apakah pembangunan DIY inklusif dan
merata?**" Di situlah dashboard ini mengambil posisi.

## 2. Pengguna dan pertanyaan bisnis

| Pengguna | Pertanyaan kunci |
|---|---|
| Bappeda/Bapperida DIY, Gubernur | Wilayah mana prioritas intervensi? Apakah target kemiskinan satu digit tercapai dan merata? |
| Pemkab/Pemkot | Bagaimana posisi kami dibanding kab/kota lain? Dimensi apa yang paling lemah? |
| DPRD, akademisi, media | Apakah pertumbuhan ekonomi dinikmati semua? Mengapa ketimpangan DIY tinggi? |
| Warga/investor | Seberapa layak upah minimum? Ke mana investasi mengalir? |

## 3. Katalog KPI

| Tema | KPI | Sumber | SDG |
|---|---|---|---|
| Kemiskinan | P0 DIY & per kab/kota, kota vs desa, jumlah penduduk miskin, garis kemiskinan | BPS (Susenas) | 1.2.1 |
| Ketimpangan | Gini ratio DIY vs nasional, Gini Kota Yogyakarta | BPS | 10.1 |
| Modal manusia | IPM DIY, kab/kota, komponen UHH/HLS/RLS/pengeluaran | BPS | 3, 4, 8 |
| Ketenagakerjaan | TPT DIY & kab/kota, TPAK, pekerja formal | BPS (Sakernas) | 8.5, 8.3 |
| Ekonomi | Pertumbuhan, PDRB per kapita, PDRB triwulanan | BPS | 8.1 |
| Upah | UMK kab/kota, UMP | SK Gubernur DIY | 8.5, 10.4 |
| Investasi & pariwisata | Investasi per kapita, hotel per 100 rb penduduk, tamu hotel bulanan | BPS DIY, DPMPTSP, Dinas Pariwisata | 8.9, 9 |

## 4. Fitur kebaruan (novelty) dan nilai tambah

1. **Dari input ke outcome.** Fokus pada dampak (kemiskinan, ketimpangan,
   modal manusia), bukan serapan anggaran. Ke depan dapat disambung dengan data
   belanja per urusan untuk analisis *value for money*.
2. **Peta kesenjangan wilayah.** Choropleth 5 kab/kota dengan 7 indikator
   terpilih, beserta peringkat.
3. **Proyeksi dengan interval ketidakpastian.** Tren linear kemiskinan DIY
   (Mar 2021–Mar 2026) dengan interval prediksi 80% hingga 2029, dan estimasi
   tahun tiap kab/kota menembus kemiskinan <10%.
4. **Indeks Kerentanan Wilayah (IKW).** Indeks komposit 5 dimensi (kemiskinan,
   pengangguran, defisit IPM, daya tanggung upah, laju penurunan kemiskinan)
   dengan **bobot yang bisa diatur pengguna** untuk uji sensitivitas prioritas.
5. **Sistem peringatan dini.** Status Kritis/Waspada/Perhatian/Aman
   berbasis ambang terhadap rata-rata DIY dan target, dengan ikon + label
   (tidak bergantung warna saja).
6. **Narasi otomatis (auto-insight).** Temuan ditulis oleh aturan analitik dari
   data, misalnya paradoks "miskin tapi bekerja" (korelasi P0 vs TPT antar
   kab/kota r ≈ −0,93) dan "pengangguran terdidik perkotaan" (Kota Yogyakarta:
   IPM tertinggi sekaligus TPT tertinggi).
7. **Indikator turunan baru: daya tanggung UMK.** UMK ÷ garis kemiskinan per
   kapita, yaitu berapa jiwa yang bisa dihidupi satu upah minimum di batas
   miskin. Menghubungkan kebijakan upah dengan kemiskinan.
8. **Simulasi kebijakan (what-if).** Pengguna mengatur percepatan penurunan
   kemiskinan dan target untuk melihat kapan setiap wilayah mencapainya.
9. **Silsilah data dan tingkat keandalan.** Setiap angka punya sumber, tautan,
   dan label keandalan (BPS primer, dokumen Pemda, sekunder, non-BPS), serta
   keterkaitan SDGs.
10. **Pipeline ETL yang dapat diulang.** `scripts/fetch_bps.py` menarik tabel
    resmi dari BPS WebAPI, sehingga dashboard tetap relevan saat rilis baru.

## 5. Temuan utama (data BPS terbaru)

- Kemiskinan DIY turun ke **9,70% (Maret 2026)**, menembus satu digit sesuai
  target Pemda, tetapi Kulon Progo (13,41%), Gunungkidul (13,27%), dan Bantul
  (10,98%) masih di atas 10%. Dengan laju 2021–2026, Kulon Progo dan
  Gunungkidul baru menembus <10% sekitar 2030.
- Gini DIY 0,414 (Sep 2025) vs nasional 0,363. Ketimpangan tertinggi justru di
  Kota Yogyakarta (0,449) dan Sleman (0,431); wilayah termiskin lebih merata.
- Wilayah termiskin memiliki TPT terendah (korelasi P0 vs TPT ≈ −0,95):
  kemiskinan di DIY adalah persoalan **produktivitas dan pendapatan**, bukan
  sekadar pengangguran. Sebaliknya Kota Yogyakarta: IPM tertinggi (89,53)
  sekaligus TPT tertinggi (4,84% Agustus 2026).
- **Daya tanggung UMK** (UMK ÷ garis kemiskinan wilayah sendiri): Kota
  Yogyakarta terendah (3,46×) karena garis kemiskinannya Rp818 ribu, sedangkan
  Gunungkidul 5,63×. UMK nominal tertinggi belum tentu paling layak.
- Investasi per kapita terkonsentrasi di Kota Yogyakarta dan Sleman.
- Tamu hotel domestik sangat musiman (puncak Desember, lembah Maret, ±3,4×).

## 6. Rekomendasi kebijakan (contoh penggunaan dashboard)

1. Prioritaskan Gunungkidul, Kulon Progo, dan Bantul (IKW tertinggi dengan
   bobot kemiskinan dominan) untuk program peningkatan produktivitas
   pertanian/UMKM dan perlindungan sosial terarah.
2. Untuk Kota Yogyakarta dan Sleman: program transisi sekolah-ke-kerja bagi
   lulusan terdidik.
3. Insentif investasi yang diarahkan ke wilayah selatan/barat (mis. koridor
   bandara YIA di Kulon Progo) dan diukur dampaknya pada P0.
4. Diversifikasi kalender pariwisata (event di bulan sepi) untuk menstabilkan
   pendapatan pelaku wisata.

## 7. Metode dan batasan

- **Proyeksi**: OLS linear pada data semesteran, interval prediksi 80%. Ini
  ekstrapolasi, bukan peramalan struktural. Sensitif terhadap guncangan
  (mis. COVID-19, sehingga data 2020 dikecualikan dari estimasi).
- **IKW**: normalisasi min-max antar 5 wilayah, jadi skor bersifat relatif.
- **Korelasi** antar 5 kab/kota bersifat deskriptif (n kecil), bukan kausal.
- **IPM 2024–2025** menggunakan pemutakhiran metode/estimasi BPS sehingga
  perbandingan langsung dengan 2020–2023 perlu hati-hati.
- **Sumber data**: panel kab/kota (kemiskinan, garis kemiskinan, Gini, TPT,
  IPM, pertumbuhan, PDRB per kapita, UMK, upah buruh) ditarik langsung dari
  **BPS WebAPI** (tabel dinamis BPS DIY). Indikator yang belum ada di API
  (komponen IPM DIY, tamu hotel, investasi, penduduk, UMK 2026, Gini DIY
  Sep 2025–Mar 2026) berasal dari dokumen Pemda/media yang mengutip BPS dan
  ditandai jelas di tab *Data & Metodologi*.
- **IPM** memakai seri BPS dengan UHH hasil SP2020 Long Form (2020–2025)
  agar konsisten antar tahun.
- **Laju penurunan** pada IKW dihitung relatif terhadap level 2021 (% per
  tahun) agar wilayah yang kemiskinannya sudah rendah tidak dihukum.

## 8. Pengembangan berikutnya

- Tambahkan data APBD per urusan untuk menghubungkan **belanja ↔ outcome**.
- Tingkat kapanewon/kalurahan (data Podes, DTSEN) untuk targeting.
- Nowcasting kemiskinan dengan data frekuensi tinggi (harga pangan, NTP, inflasi bulanan).
