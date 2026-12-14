# Dashboard Pembangunan Inklusif D.I. Yogyakarta

Tugas mata kuliah **Business Intelligence**: dashboard daerah asal (D.I. Yogyakarta)
berbasis data **BPS**. Dashboard ini sengaja melengkapi "Dashboard Pembangunan"
Pemda DIY yang berfokus pada serapan anggaran, dengan menyorot **dampak
pembangunan**: kemiskinan, ketimpangan, modal manusia, pekerjaan, upah,
investasi, dan pariwisata per kabupaten/kota.

![Ringkasan](docs/img/hal0.png)

## Fitur

| Halaman | Isi | Nilai tambah |
|---|---|---|
| 🏠 Ringkasan | KPI + perubahan, **temuan otomatis**, **peringatan dini** | Narasi dibangkitkan dari data |
| 📉 Kemiskinan & Ketimpangan | Tren P0 DIY + **proyeksi 2029 (interval 80%)**, Gini DIY vs nasional, kota vs desa, P0 kab/kota | Jarak ke target satu digit |
| 🗺️ Kesenjangan Wilayah | **Peta choropleth** 7 indikator, peringkat, IPM vs P0, paradoks P0 vs TPT | Analisis spasial |
| 🧭 Indeks Kerentanan | **Indeks komposit 5 dimensi** dengan bobot yang bisa diatur | Prioritas intervensi |
| 💼 Ekonomi, Upah & Pariwisata | Pertumbuhan, PDRB triwulanan, **daya tanggung UMK**, investasi per kapita vs P0, musiman wisata | Indikator turunan baru |
| 🧪 Simulasi Kebijakan | What-if percepatan penurunan kemiskinan & target | Skenario |
| 📚 Data & Metodologi | Silsilah data, label keandalan, tautan sumber, SDGs, unduh CSV | Transparansi |

### Desain bernuansa Jawa–Ngayogyakarta

Tema visual "Pendhapa Enjing" di `app/tema.py`: kartu kaca putih lembut di atas
latar gading-biru bermotif **kawung** samar, dengan warna utama **biru keraton** dan
aksen **emas prada**, garis **parang** dan **tumpal**, serta ornamen sudut. Angka
memakai font **Outfit** (angka lurus dan sejajar) agar mudah dibaca, dengan desimal
koma gaya Indonesia. Judul halaman, judul bagian, dan judul grafik diberi kartu. Isinya:

- **Bilah atas** dengan logo **gunungan**, tanggal Jawa lengkap dengan
  **pasaran** (Legi–Kliwon), dan label *proyek tugas, bukan produk resmi Pemda*.
- **Warta Terkini**, ticker rilis BPS dan temuan otomatis.
- **Hero Pendhapa** berfoto Pagelaran Kraton dengan lapis biru keraton, ditambah
  kartu salam beraksara Jawa dengan topeng dan medali **ISTIMEWA**.
- **Kartu KPI** berikon budaya (blangkon, caping, lumbung, topeng), donut
  sebaran penduduk miskin, linimasa capaian, umpan peringatan dini,
  **aksi cepat** ke tiap halaman, dan grafik kinerja berindeks 2019=100.
- **Sidebar** dengan gunungan "Yogyakarta Istimewa", aksara Jawa, dan motto
  *Hamemayu Hayuning Bawana*.

- **Animasi pembuka "Sugeng Rawuh"**: tirai terbuka, gunungan bercahaya, lalu
  salam beraksara Jawa sebelum masuk ke dashboard (sekali per sesi, ±5 detik).
- **Foto budaya**: Pagelaran Kraton pada hero, topeng pada kartu salam, gunungan
  pada sidebar, dan galeri *Pusaka budaya* (Sendratari Ramayana, keris, topeng).

Ornamen garis (kawung, parang, tumpal, ikon) digambar sendiri sebagai SVG. Foto di
`app/static/` disediakan oleh pemilik proyek untuk keperluan tugas kuliah
(nonkomersial); hak cipta tetap milik fotografer aslinya, dan sumbernya perlu
dicantumkan bila dashboard dipublikasikan. Tidak memakai lambang resmi Pemda DIY.
Angka tetap dari BPS, bukan angka contoh mockup.
Warna grafik kab/kota tervalidasi aman buta warna pada latar terang (validator palet
skill dataviz); empat warna berkontras < 3:1 sehingga grafik dilengkapi label langsung,
tooltip, dan tabel.

![Kesenjangan](docs/img/hal2.png)

![Kemiskinan](docs/img/hal1.png)

Konsep lengkap, kritik dashboard Pemda, katalog KPI, dan metode: [docs/KONSEP.md](docs/KONSEP.md).

## Menjalankan

```bash
pip install -r requirements.txt
streamlit run app/app.py
```

## Hosting (Streamlit Cloud + Vercel)

Vercel tidak bisa menjalankan Streamlit, karena Streamlit butuh server Python yang
terus hidup dengan koneksi websocket, sedangkan Vercel hanya menjalankan halaman
statis dan fungsi serverless singkat. Jadi dipakai dua bagian:

1. **Aplikasi dashboard → [Streamlit Community Cloud](https://share.streamlit.io)** (gratis).
   *Create app* → pilih repo ini, branch `claude/project-thread-h95tgc`, main file
   `app/app.py`, dan atur subdomain (misalnya `jogja-inklusif`). Data sudah ada di
   repo, jadi API key BPS **tidak** perlu dipasang di sana.
2. **Halaman depan → Vercel**. *Add New Project* → impor repo ini → **Root Directory:
   `web`**, framework *Other*, lalu deploy. Halaman `web/index.html` memutar animasi
   "Sugeng Rawuh" lalu menampilkan dashboard Streamlit penuh layar (iframe
   `?embed=true&intro=0`, sehingga animasinya tidak terulang).
   Ubah konstanta `STREAMLIT_URL` di `web/index.html` sesuai alamat dari langkah 1.

Kalau hanya memakai Streamlit Cloud, animasi pembuka tetap tampil karena juga
dibuat di dalam aplikasi.

## Struktur

```
app/app.py              UI Streamlit (7 halaman, navigasi sidebar)
app/tema.py             tema Jawa–Jogja: CSS, motif batik, gunungan, siluet Tugu–Merapi–joglo
app/analytics.py        proyeksi, indeks komposit, peringatan dini, narasi otomatis
data/indikator_diy.csv  data format panjang: kode, wilayah, periode, nilai, sumber, catatan
data/sumber.csv         daftar sumber + URL + jenis keandalan
data/meta_indikator.csv nama, satuan, arah, SDG, tema tiap indikator
data/geo/               batas kab/kota DIY (GeoJSON)
scripts/build_seed.py   menyusun indikator_diy.csv dari angka terverifikasi
scripts/fetch_bps.py    ETL dari BPS WebAPI (butuh API key gratis)
scripts/gabung_bps.py   menimpa seed dengan angka resmi BPS API
data/bps_api/           salinan tabel mentah BPS API (tanpa key)
docs/KONSEP.md          kritik, konsep, KPI, metode, batasan
```

## Sumber data

Setiap angka di `data/indikator_diy.csv` menunjuk ke satu baris di
`data/sumber.csv`. Sebagian besar (±85%) adalah **tabel dinamis resmi BPS
Provinsi DIY** yang ditarik lewat BPS WebAPI (salinannya di `data/bps_api/`):
persentase & jumlah penduduk miskin, garis kemiskinan, Gini, TPT, IPM (UHH
SP2020), pertumbuhan PDRB, PDRB per kapita, UMK, dan upah buruh per kab/kota,
serta kemiskinan/Gini/garis kemiskinan DIY per semester. Jenis keandalan:

- **bps_primer**: tabel dinamis BPS (WebAPI) dan rilis BPS langsung, mis. [BRS IPM DIY 2025](https://yogyakarta.bps.go.id/en/pressrelease/2025/11/05/1672/indeks-pembangunan-manusia--ipm--daerah-istimewa-yogyakarta-tahun-2025.html), [Ketenagakerjaan DIY Agustus 2025](https://yogyakarta.bps.go.id/en/pressrelease/2025/11/05/1670/keadaan-ketenagakerjaan-d-i--yogyakarta-agustus-2025.html), [Gini nasional Sep 2025](https://www.bps.go.id/id/pressrelease/2026/02/05/2535/gini-ratio-september-2025-tercatat-sebesar-0-363-.html).
- **dokumen_resmi_pemda**: [Ringkasan LPPD DIY 2025](https://ppid.jogjaprov.go.id/informasi/unduh/114f3b8a-7d48-46a2-ab5c-d305e48c555a), yang mengutip BPS (kemiskinan, Gini, IPM, TPT, PDRB), Dukcapil (penduduk), DPMPTSP (investasi), Dinas Pariwisata (tamu hotel).
- **sekunder_kutip_bps**: hanya untuk angka yang belum ada di API (Gini DIY Maret 2026).
- **non_bps**: UMK/UMP (penetapan Gubernur DIY, via detikJogja).

Batas wilayah: GADM level 2 via [rifani/geojson-political-indonesia](https://github.com/rifani/geojson-political-indonesia) (GADM bebas untuk penggunaan akademik/nonkomersial).

### Memperbarui data dari BPS WebAPI

```bash
# 1. daftar & buat App ID: https://webapi.bps.go.id/developer/
#    JANGAN commit key; simpan sebagai variabel lingkungan.
export BPS_API_KEY=xxxx
# 2. (opsional) cari id variabel lain (domain 3400 = Provinsi DIY)
python scripts/fetch_bps.py cari --kata "penduduk miskin"
# 3. tarik ulang tabel yang dipakai dashboard (API membatasi 3 tahun per panggilan; skrip memecahnya otomatis)
python scripts/fetch_bps.py tarik --var 142 134 168 333 291 524 374 383 695 272 459 458 343
# 4. susun ulang dataset: seed + timpa dengan angka resmi BPS
python scripts/build_seed.py && python scripts/gabung_bps.py
```

Variabel BPS yang dipakai: 142 P0 kab/kota, 134 jumlah miskin, 168 garis
kemiskinan, 333 Gini, 291 TPT, 524 IPM (UHH SP2020), 374 PDRB per kapita,
383 laju pertumbuhan PDRB, 695 upah buruh, 272 UMK/UMP, 459/458/343
kemiskinan/Gini/garis kemiskinan DIY per semester.

## Catatan metodologi

Proyeksi = tren linear OLS (ekstrapolasi, bukan target resmi). Indeks
kerentanan = min-max relatif antar 5 wilayah. Korelasi antar 5 kab/kota
bersifat deskriptif. IPM 2024–2025 memakai pemutakhiran BPS sehingga
perbandingan dengan 2020–2023 perlu hati-hati. Lihat [docs/KONSEP.md](docs/KONSEP.md) §7.
