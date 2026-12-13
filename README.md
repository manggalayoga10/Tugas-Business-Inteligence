# Dashboard Pembangunan Inklusif D.I. Yogyakarta

Tugas mata kuliah **Business Intelligence**: dashboard daerah asal (D.I. Yogyakarta)
berbasis data **BPS**. Dashboard ini sengaja melengkapi "Dashboard Pembangunan"
Pemda DIY yang berfokus pada serapan anggaran, dengan menyorot **dampak
pembangunan**: kemiskinan, ketimpangan, modal manusia, pekerjaan, upah,
investasi, dan pariwisata per kabupaten/kota.

![Ringkasan](docs/img/tab0.png)

## Fitur

| Tab | Isi | Nilai tambah |
|---|---|---|
| 🏠 Ringkasan | KPI + perubahan, **temuan otomatis**, **peringatan dini** | Narasi dibangkitkan dari data |
| 📉 Kemiskinan & Ketimpangan | Tren P0 DIY + **proyeksi 2029 (interval 80%)**, Gini DIY vs nasional, kota vs desa, P0 kab/kota | Jarak ke target satu digit |
| 🗺️ Kesenjangan Wilayah | **Peta choropleth** 7 indikator, peringkat, IPM vs P0, paradoks P0 vs TPT | Analisis spasial |
| 🧭 Indeks Kerentanan | **Indeks komposit 5 dimensi** dengan bobot yang bisa diatur | Prioritas intervensi |
| 💼 Ekonomi, Upah & Pariwisata | Pertumbuhan, PDRB triwulanan, **daya tanggung UMK**, investasi per kapita vs P0, musiman wisata | Indikator turunan baru |
| 🧪 Simulasi Kebijakan | What-if percepatan penurunan kemiskinan & target | Skenario |
| 📚 Data & Metodologi | Silsilah data, label keandalan, tautan sumber, SDGs, unduh CSV | Transparansi |

Konsep lengkap, kritik dashboard Pemda, katalog KPI, dan metode: [docs/KONSEP.md](docs/KONSEP.md).

## Menjalankan

```bash
pip install -r requirements.txt
streamlit run app/app.py
```

Untuk publikasi gratis: push repo ini lalu deploy di Streamlit Community Cloud
(main file: `app/app.py`).

## Struktur

```
app/app.py              UI Streamlit (7 tab)
app/analytics.py        proyeksi, indeks komposit, peringatan dini, narasi otomatis
data/indikator_diy.csv  data format panjang: kode, wilayah, periode, nilai, sumber, catatan
data/sumber.csv         daftar sumber + URL + jenis keandalan
data/meta_indikator.csv nama, satuan, arah, SDG, tema tiap indikator
data/geo/               batas kab/kota DIY (GeoJSON)
scripts/build_seed.py   menyusun indikator_diy.csv dari angka terverifikasi
scripts/fetch_bps.py    ETL dari BPS WebAPI (butuh API key gratis)
docs/KONSEP.md          kritik, konsep, KPI, metode, batasan
```

## Sumber data

Setiap angka di `data/indikator_diy.csv` menunjuk ke satu baris di
`data/sumber.csv`. Jenis keandalan:

- **bps_primer**: rilis BPS (BRS/berita) langsung, mis. [BRS IPM DIY 2025](https://yogyakarta.bps.go.id/en/pressrelease/2025/11/05/1672/indeks-pembangunan-manusia--ipm--daerah-istimewa-yogyakarta-tahun-2025.html), [Ketenagakerjaan DIY Agustus 2025](https://yogyakarta.bps.go.id/en/pressrelease/2025/11/05/1670/keadaan-ketenagakerjaan-d-i--yogyakarta-agustus-2025.html), [Gini nasional Sep 2025](https://www.bps.go.id/id/pressrelease/2026/02/05/2535/gini-ratio-september-2025-tercatat-sebesar-0-363-.html).
- **dokumen_resmi_pemda**: [Ringkasan LPPD DIY 2025](https://ppid.jogjaprov.go.id/informasi/unduh/114f3b8a-7d48-46a2-ab5c-d305e48c555a), yang mengutip BPS (kemiskinan, Gini, IPM, TPT, PDRB), Dukcapil (penduduk), DPMPTSP (investasi), Dinas Pariwisata (tamu hotel).
- **sekunder_kutip_bps**: media/portal data yang mengutip BPS (Databoks, GoodStats, Radar Jogja, dll.) untuk panel kab/kota. **Perlu diverifikasi ulang** ke tabel BPS.
- **non_bps**: UMK/UMP (penetapan Gubernur DIY, via detikJogja).

Batas wilayah: GADM level 2 via [rifani/geojson-political-indonesia](https://github.com/rifani/geojson-political-indonesia) (GADM bebas untuk penggunaan akademik/nonkomersial).

### Melengkapi data resmi dari BPS WebAPI

Tabel dinamis di yogyakarta.bps.go.id dimuat dengan JavaScript sehingga tidak
bisa disalin otomatis. Gunakan API resmi:

```bash
# 1. daftar & buat App ID: https://webapi.bps.go.id/developer/
export BPS_API_KEY=xxxx
# 2. cari id variabel (domain 3400 = Provinsi DIY)
python scripts/fetch_bps.py cari --kata "penduduk miskin"
# 3. tarik dan gabungkan ke dataset dashboard
python scripts/fetch_bps.py tarik --var <ID> --kode p0 --gabung
```

## Catatan metodologi

Proyeksi = tren linear OLS (ekstrapolasi, bukan target resmi). Indeks
kerentanan = min-max relatif antar 5 wilayah. Korelasi antar 5 kab/kota
bersifat deskriptif. IPM 2024–2025 memakai pemutakhiran BPS sehingga
perbandingan dengan 2020–2023 perlu hati-hati. Lihat [docs/KONSEP.md](docs/KONSEP.md) §7.
