# Jambi Inklusif: Dashboard Wilayah Provinsi Jambi

Tugas mata kuliah **Business Intelligence**, versi Provinsi Jambi. Aplikasi ini berdiri sendiri di folder
`jambi/`; dashboard D.I. Yogyakarta di akar repo tidak berubah.

![Ringkasan](docs/img/ringkasan.png)

## Fitur

| Halaman | Isi | Baru dibanding versi DIY |
|---|---|---|
| Ringkasan | KPI, lintasan kemiskinan, perbandingan 11 wilayah, peringatan dini, 9 temuan otomatis | Porsi warga vs porsi warga miskin |
| Kemiskinan | Tren dan proyeksi 2029 (interval 80%), kota vs desa, Gini, posisi di Sumatera | Kedalaman kemiskinan (P1) |
| Kesenjangan | Peta 11 kabupaten/kota lintas tahun, peringkat, hubungan antar-indikator | **Tipologi Klassen**, **Indeks Williamson** |
| Kerentanan | Indeks komposit 5 dimensi dengan bobot yang bisa digeser | **Uji ketahanan 500 bobot acak** |
| Profil Wilayah | Rapor 13 indikator satu wilayah dan pembandingnya | **Halaman baru**, rapor bisa diunduh |
| Ekonomi | Pertumbuhan, upah minimum 2026 dan 2027, daya tanggung UMK, investasi, pariwisata | Upah 2027 |
| Komoditas | Nilai tukar petani, struktur PDRB, ekspor batu bara, CPO, pinang, kopi | **Halaman baru** |
| Simulasi | Percepatan penurunan kemiskinan | **Uji guncangan harga komoditas** |
| Data | 5.480 angka, sumber, metode, batasan, unduh CSV | |

Konsep, kritik, dan metode: [docs/KONSEP.md](docs/KONSEP.md).

## Warna

Marun `#7a1f2e`, emas songket `#c8962e`, hijau Batanghari `#0f8f7e`, latar `#f8f5f3`. Warna grafik lolos uji buta
warna; kuning berkontras rendah sehingga selalu didampingi label. Logo angso duo, candi, Gentala Arasy, dan
Gunung Kerinci digambar sendiri sebagai SVG. Lambang resmi pemerintah tidak dipakai.

## Menjalankan

```bash
pip install -r requirements.txt          # dari akar repo
streamlit run jambi/app/app.py
```

## Hosting

1. **Streamlit Community Cloud**: *Create app*, pilih repo ini, main file `jambi/app/app.py`. Data sudah ada di repo,
   jadi API key BPS tidak perlu dipasang.
2. **Vercel (opsional)**: impor repo ini dengan *Root Directory* `jambi/web`, lalu isi `STREAMLIT_URL` di
   `jambi/web/index.html` dengan alamat dari langkah 1.

## Memperbarui data

```bash
export BPS_API_KEY=xxxx                   # jangan pernah di-commit
python jambi/scripts/fetch_bps.py         # 31 tabel ke jambi/data/bps_api/
python jambi/scripts/susun_data.py        # indikator_jambi.csv, sumber.csv
```

BPS menolak permintaan yang terlalu cepat (HTTP 429). Skrip mengulang otomatis dan tidak menyimpan tabel yang
tidak lengkap. Angka UMK ditulis di `susun_data.py` karena belum ada di API BPS.

## Sumber

Tabel dinamis BPS (99,6% angka). UMK 2026 dari
[GoodStats](https://data.goodstats.id/statistic/simak-daftar-umk-jambi-2026-Mrta2) dan UMK 2027 dari
[Dataloka](https://dataloka.id/ekonomi/15393/daftar-umk-jambi-2027/), keduanya mengutip penetapan Pemprov Jambi.
Batas wilayah: BPS (2020) via HDX, CC BY 3.0 IGO, lewat paket npm `@nusawilayah/geo-data`; bersifat ilustratif.
