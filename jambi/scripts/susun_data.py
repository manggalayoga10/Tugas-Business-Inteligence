"""ETL langkah 2: ubah salinan tabel BPS (data/bps_api/) menjadi data/indikator_jambi.csv,
data/sumber.csv, dan data/geo/jambi_kabkota.geojson.

    python scripts/susun_data.py
"""
import base64
import csv
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, SNAP = ROOT / "data", ROOT / "data" / "bps_api"
PROV, NAS = "Provinsi Jambi", "Indonesia"

WIL = {"kerinci": "Kerinci", "merangin": "Merangin", "sarolangun": "Sarolangun", "batanghari": "Batang Hari",
       "muarojambi": "Muaro Jambi", "tanjungjabungtimur": "Tanjab Timur", "tanjabtimur": "Tanjab Timur",
       "tanjungjabungbarat": "Tanjab Barat", "tanjabbarat": "Tanjab Barat", "tebo": "Tebo", "bungo": "Bungo",
       "kotajambi": "Kota Jambi", "sungaipenuh": "Sungai Penuh", "kotasungaipenuh": "Sungai Penuh",
       "provinsijambi": PROV}
BULAN = {b: f"{i:02d}" for i, b in enumerate(
    ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober",
     "November", "Desember"], 1)}
SEM = {"Semester 1 (Maret)": "03", "Semester 2 (September)": "09"}
baris: list[dict] = []


def wil(nama: str) -> str | None:
    return WIL.get(nama.lower().replace(" ", "").replace("kabupaten", ""))


def baca(dom: str, var: int) -> pd.DataFrame:
    return pd.read_csv(SNAP / f"{dom}_{var}.csv")


def tambah(kode, wilayah, periode, nilai, sumber, rincian="", catatan=""):
    baris.append(dict(kode=kode, wilayah=wilayah, rincian=rincian, periode=str(periode), nilai=round(float(nilai), 4),
                      sumber=sumber, catatan=catatan))


# --- 1. tabel per kabupaten/kota: var -> (kode, bulan survei, faktor)
for var, (kode, bln, f) in {
    943: ("p0", "03", 1), 33: ("jml_miskin", "03", 1), 946: ("gk", "03", .001), 942: ("p1", "03", 1),
    945: ("p2", "03", 1), 51: ("gini", "03", 1), 2132: ("ipm", "", 1), 2133: ("uhh", "", 1), 543: ("hls", "", 1),
    1937: ("rls", "", 1), 1936: ("pengeluaran_pk", "", 1), 402: ("pdrb_kapita", "", .001),
    1964: ("pdrb_adhk", "", 1), 2190: ("pertumbuhan", "", 1), 2108: ("penduduk", "", 1000),
}.items():
    for r in baca("1500", var).itertuples():
        w = wil(r.wilayah)
        if w is None:
            raise ValueError(f"wilayah tak dikenal: {r.wilayah} (var {var})")
        if kode == "p0" and w == PROV:
            continue  # provinsi diambil dari seri semesteran nasional (bagian 2)
        tambah(kode, w, f"{r.tahun}-{bln}" if bln else r.tahun, r.nilai * f, f"BPS1500_{var}")
for r in baca("1500", 844).itertuples():
    for kode, tv in {"tpt": "(TPT)", "tpak": "(TPAK)"}.items():
        if tv in r.turvar:
            tambah(kode, wil(r.wilayah), f"{r.tahun}-08", r.nilai, "BPS1500_844")

# --- 2. seri provinsi & nasional dari tabel nasional
SUMATERA = {"ACEH": "Aceh", "SUMATERA UTARA": "Sumatera Utara", "SUMATERA BARAT": "Sumatera Barat", "RIAU": "Riau",
            "SUMATERA SELATAN": "Sumatera Selatan", "BENGKULU": "Bengkulu", "LAMPUNG": "Lampung",
            "KEP. BANGKA BELITUNG": "Kep. Babel", "KEP. RIAU": "Kep. Riau", "JAMBI": PROV, "INDONESIA": NAS}
for var, kode, akhir in ((192, "p0", {"Jumlah": "", "Perkotaan": "_kota", "Perdesaan": "_desa"}),
                         (98, "gini", {"Perkotaan+Perdesaan": "", "Perkotaan": "_kota", "Perdesaan": "_desa"})):
    for r in baca("0000", var).itertuples():
        w = SUMATERA[r.wilayah]
        if akhir[r.turvar] and w not in (PROV, NAS):
            continue
        tambah(kode + akhir[r.turvar], w, f"{r.tahun}-{SEM[r.subperiode]}", r.nilai, f"BPS0000_{var}")
for r in baca("0000", 543).itertuples():
    tambah("tpt", SUMATERA[r.wilayah], f"{r.tahun}-{BULAN[r.subperiode]}", r.nilai, "BPS0000_543")
for r in baca("0000", 793).itertuples():
    if r.wilayah == "JAMBI":
        tambah("investasi_pmdn", PROV, r.tahun, r.nilai / 1000, "BPS0000_793")
for r in baca("0000", 1840).itertuples():
    if r.wilayah == "JAMBI" and r.turvar == "Investasi":
        tambah("investasi_pma", PROV, r.tahun, r.nilai, "BPS0000_1840")

# --- 3. komoditas, sektor, wisata
for r in baca("1500", 37).itertuples():
    if r.subperiode in BULAN and "5." not in r.wilayah.replace("5. Perikanan", ""):
        nama = r.wilayah.split(". ")[-1].replace("Pertenakan", "Peternakan")
        nama = "Gabungan" if "NTP" in nama else nama
        tambah("ntp", PROV, f"{r.tahun}-{BULAN[r.subperiode]}", r.nilai, "BPS1500_37", nama)
for var, nama in {2182: "Minyak sawit (CPO)", 2183: "Kopi", 2184: "Batu bara", 2185: "Pinang"}.items():
    for r in baca("1500", var).itertuples():
        nilai = "FOB" in r.wilayah
        tambah("ekspor_nilai" if nilai else "ekspor_volume", PROV, r.tahun, r.nilai / 1e6, f"BPS1500_{var}", nama)
for r in baca("1500", 182).itertuples():
    tambah("pdrb_sektor", PROV, r.tahun, r.nilai, "BPS1500_182",
           "Total" if r.wilayah.startswith("PRODUK") else r.wilayah)
for r in baca("1500", 465).itertuples():
    if r.subperiode.startswith("Triwulan") and r.wilayah[:2] in ("A.", "B.", "C.", "PR"):
        q = ["I", "II", "III", "IV"].index(r.subperiode.split()[1]) + 1
        tambah("pertumbuhan_yoy", PROV, f"{r.tahun}-Q{q}", r.nilai, "BPS1500_465",
               "Total" if r.wilayah.startswith("PRODUK") else r.wilayah)
for r in baca("1500", 2166).itertuples():
    tambah("wisnus", wil(r.wilayah), f"{r.tahun}-{BULAN[r.subperiode]}", r.nilai, "BPS1500_2166")
for r in baca("1500", 494).itertuples():
    if (r.tahun, r.wilayah) == (2026, "Oktober"):
        continue  # tertulis 5,35% di tabel sumber, hampir pasti salah letak koma: tidak dipakai
    tambah("tpk", PROV, f"{r.tahun}-{BULAN[r.wilayah]}", r.nilai, "BPS1500_494")

# --- 4. upah minimum (penetapan Gubernur Jambi; tidak tersedia per kab/kota di API BPS)
for r in baca("1500", 2118).itertuples():
    tambah("ump", PROV, r.tahun, r.nilai, "BPS1500_2118")
UMP = {2026: 3471497, 2027: 3711516}
UMK = {2026: {"Kota Jambi": 3868963, "Muaro Jambi": 3651917, "Tanjab Barat": 3551430, "Sarolangun": 3533562,
              "Tanjab Timur": 3486521},
       2027: {"Kota Jambi": 4142653, "Muaro Jambi": 3924716, "Tanjab Barat": 3806920, "Sarolangun": 3773632,
              "Tanjab Timur": 3772558, "Batang Hari": 3719292}}
KAB = [w for w in dict.fromkeys(WIL.values()) if w != PROV]
for th, ump in UMP.items():
    tambah("ump", PROV, th, ump, f"UMK{th}")
    for w in KAB:
        tambah("umk", w, th, UMK[th].get(w, ump), f"UMK{th}", catatan="" if w in UMK[th] else "mengikuti UMP")

df = pd.DataFrame(baris)
kunci = ["kode", "wilayah", "rincian", "periode"]
ganda = df[df.duplicated(kunci, keep=False)]
# TPT provinsi/kab memakai tabel berbeda; tidak boleh ada duplikat tersisa
if len(ganda):
    raise SystemExit(f"Duplikat:\n{ganda}")
df.to_csv(DATA / "indikator_jambi.csv", index=False, quoting=csv.QUOTE_MINIMAL)

# --- sumber
sumber = []
for k in sorted(df.sumber.unique()):
    if k.startswith("BPS"):
        dom, var = k[3:].split("_")
        situs, penerbit = (("https://jambi.bps.go.id", "BPS Provinsi Jambi") if dom == "1500"
                           else ("https://www.bps.go.id", "BPS"))
        judul = baca(dom, int(var)).judul.iloc[0]
        sumber.append(dict(kode_sumber=k, nama_sumber=f"{penerbit}: {judul}", penerbit_asli=penerbit, jenis="bps_primer",
                           url=f"{situs}/id/statistics-table/2/{base64.b64encode(f'{var}#2'.encode()).decode()}/"))
sumber += [
    dict(kode_sumber="UMK2026", nama_sumber="UMP & UMK Jambi 2026 (SK Gubernur Jambi, dikutip GoodStats)",
         penerbit_asli="Pemprov Jambi", jenis="non_bps",
         url="https://data.goodstats.id/statistic/simak-daftar-umk-jambi-2026-Mrta2"),
    dict(kode_sumber="UMK2027", nama_sumber="UMP & UMK Jambi 2027 (Disnakertrans Jambi, dikutip Dataloka)",
         penerbit_asli="Pemprov Jambi", jenis="non_bps", url="https://dataloka.id/ekonomi/15393/daftar-umk-jambi-2027/"),
]
pd.DataFrame(sumber).to_csv(DATA / "sumber.csv", index=False)
print(f"{len(df)} angka, {df.kode.nunique()} indikator, {len(sumber)} sumber")

# --- batas wilayah (sekali saja): taruh kabupaten/15.geojson dari paket npm @nusawilayah/geo-data di data/geo/
asal = DATA / "geo" / "15.geojson"
if asal.exists():
    g = json.loads(asal.read_text())
    for f in g["features"]:
        f["id"] = wil(f["properties"]["nama"].replace("Kabupaten ", ""))
        f["properties"] = {"wilayah": f["id"], "kode": f["properties"]["kode"]}
    assert {f["id"] for f in g["features"]} == set(KAB)
    (DATA / "geo" / "jambi_kabkota.geojson").write_text(json.dumps(g))
