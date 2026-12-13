"""Menyusun data/indikator_diy.csv (format panjang) dari angka yang sudah
diverifikasi terhadap sumber di data/sumber.csv.

Setiap angka di sini disalin dari sumber yang disebut di kolom `sumber`.
Jangan menambah angka tanpa sumber. Untuk memperbarui/menambah data resmi
secara otomatis gunakan scripts/fetch_bps.py (BPS WebAPI).
"""
import csv
from pathlib import Path

KP, BTL, GK, SLM, KOTA, DIY, NAS = ("Kulon Progo", "Bantul", "Gunungkidul",
                                   "Sleman", "Kota Yogyakarta", "DIY", "Indonesia")
rows = []


def add(kode, wilayah, periode, nilai, sumber, catatan=""):
    rows.append(dict(kode=kode, wilayah=wilayah, periode=periode,
                     nilai=nilai, sumber=sumber, catatan=catatan))


# ---------------- Kemiskinan (P0, %) DIY semesteran ----------------
# RLPPD DIY 2025 grafik (BPS 2026). BPS tidak merilis data provinsi Sept 2023.
for per, v in [("2021-03", 12.80), ("2021-09", 11.91), ("2022-03", 11.34),
               ("2022-09", 11.49), ("2023-03", 11.04), ("2024-03", 10.83),
               ("2024-09", 10.40), ("2025-03", 10.23), ("2025-09", 10.08)]:
    add("p0", DIY, per, v, "RLPPD25", "urutan grafik dipetakan ke periode Susenas; titik akhir dikonfirmasi BPS")
add("p0", DIY, "2020-03", 12.28, "DBK_MISKIN_M21")
add("p0", DIY, "2026-03", 9.70, "DBK_MISKIN_M26")
add("p0", NAS, "2024-09", 8.57, "BPS_MISKIN_SEP24")
# Jumlah penduduk miskin (ribu jiwa)
for per, v, s in [("2024-09", 430.47, "BPS_MISKIN_SEP24"), ("2025-03", 425.82, "RLPPD25"),
                  ("2025-09", 422.79, "RLPPD25"), ("2026-03", 408.87, "DBK_MISKIN_M26")]:
    add("jml_miskin", DIY, per, v, s)
# Kota vs desa
for per, k, d in [("2024-09", 10.11, 11.31), ("2025-03", 10.16, 10.46), ("2025-09", 9.99, 10.37)]:
    add("p0_kota", DIY, per, k, "RLPPD25")
    add("p0_desa", DIY, per, d, "RLPPD25")

# Kemiskinan kab/kota (Maret)
for w, v in [(KP, 18.38), (GK, 17.69), (BTL, 14.04), (SLM, 8.64), (KOTA, 7.69)]:
    add("p0", w, "2021-03", v, "DBK_MISKIN_M21")
add("p0", KP, "2023-03", 15.64, "RJ_MISKIN_M23")
add("p0", GK, "2023-03", 15.60, "RJ_MISKIN_M23", "disebut 0,04 poin di bawah Kulon Progo")
for w, v in [(KP, 15.62), (GK, 15.18), (BTL, 11.66), (SLM, 7.46), (KOTA, 6.26)]:
    add("p0", w, "2024-03", v, "HAI_MISKIN_M24")
for w, v in [(KP, 14.53), (GK, 14.15), (BTL, 11.54), (SLM, 6.71), (KOTA, 6.14)]:
    add("p0", w, "2025-03", v, "DBK_MISKIN_M25")

# Garis kemiskinan DIY (ribu Rp/kapita/bulan)
for y, v in [(2020, 463.47), (2021, 482.85), (2022, 521.67), (2023, 573.02),
             (2024, 602.43), (2025, 626.36), (2026, 672.75)]:
    add("gk", DIY, f"{y}-03", v, "GS_GK", "periode Maret diasumsikan; cek ulang ke Statistik Kemiskinan DIY")

# ---------------- Ketimpangan (Gini) ----------------
for per, v in [("2021-03", 0.441), ("2021-09", 0.436), ("2022-03", 0.439),
               ("2022-09", 0.459), ("2023-03", 0.449), ("2024-03", 0.435),
               ("2025-03", 0.426), ("2025-09", 0.414)]:
    add("gini", DIY, per, v, "RLPPD25")
add("gini", DIY, "2024-09", 0.428, "BPS_MISKIN_SEP24")
add("gini", DIY, "2026-03", 0.411, "SUARA_GINI")
add("gini", KOTA, "2024", 0.449, "SUARA_GINI", "tertinggi di antara kab/kota DIY")
add("gini", NAS, "2024-09", 0.381, "BPS_GINI_NAS_S24")
add("gini", NAS, "2025-03", 0.375, "BPS_GINI_NAS_M25")
add("gini", NAS, "2025-09", 0.363, "BPS_GINI_NAS_S25")

# ---------------- IPM ----------------
for y, d, n in [(2020, 79.97, 71.94), (2021, 80.22, 72.29), (2022, 80.64, 72.91),
                (2023, 81.09, 74.39), (2024, 81.62, 75.02), (2025, 82.48, 75.90)]:
    add("ipm", DIY, str(y), d, "RLPPD25")
    add("ipm", NAS, str(y), n, "RLPPD25")
for y, uhh, hls, rls, pp in [(2021, 75.04, 15.64, 9.64, 14111), (2022, 75.08, 15.65, 9.75, 14482),
                             (2023, 75.18, 15.66, 9.83, 14924), (2024, 75.36, 15.70, 9.92, 15361),
                             (2025, 75.64, 15.78, 10.20, 15855)]:
    add("uhh", DIY, str(y), uhh, "RLPPD25")
    add("hls", DIY, str(y), hls, "RLPPD25")
    add("rls", DIY, str(y), rls, "RLPPD25")
    add("pengeluaran_pk", DIY, str(y), pp, "RLPPD25")
ipm_kab = {KP: [74.46, 74.71, 75.46, 75.79], BTL: [80.01, 80.28, 80.69, 81.39],
           GK: [69.98, 70.16, 70.96, 71.24], SLM: [83.84, 84.00, 84.31, 84.77],
           KOTA: [86.61, 87.18, 87.69, 88.28]}
for w, vals in ipm_kab.items():
    for y, v in zip(range(2020, 2024), vals):
        add("ipm", w, str(y), v, "BJ_IPM")
add("ipm", KOTA, "2024", 89.10, "BPS_IPM24N")
for w, v, c in [(KOTA, 89.53, ""), (SLM, 86.53, "teks RLPPD 86,53; grafik 86,35"),
                (BTL, 83.03, ""), (KP, 76.97, ""), (GK, 73.13, "")]:
    add("ipm", w, "2025", v, "RLPPD25", c)

# ---------------- Ketenagakerjaan ----------------
add("tpt", DIY, "2023-08", 3.69, "BPS_TPT_AGS24", "diturunkan: 3,48 + 0,21 poin")
add("tpt", DIY, "2024-08", 3.48, "BPS_TPT_AGS24")
add("tpt", DIY, "2025-08", 3.46, "BPS_TPT_AGS25")
add("tpt", DIY, "2025-11", 3.30, "RLPPD25")
add("tpak", DIY, "2025-08", 74.74, "BPS_TPT_AGS25")
add("pekerja_formal", DIY, "2025-08", 46.03, "BPS_TPT_AGS25")
for w, v in [(KOTA, 5.72), (SLM, 4.07), (BTL, 3.57), (GK, 2.15), (KP, 2.14)]:
    add("tpt", w, "2025-08", v, "RJ_TPT25", "periode Agustus diasumsikan (Sakernas tahunan kab/kota)")

# ---------------- Ekonomi ----------------
for y, v in [(2021, 5.53), (2022, 5.15), (2023, 5.07), (2024, 5.03), (2025, 5.49)]:
    add("pertumbuhan", DIY, str(y), v, "RLPPD25")
for y, v in [(2020, 38.32), (2021, 40.62), (2022, 44.85), (2023, 48.54), (2024, 51.47), (2025, 55.04)]:
    add("pdrb_kapita", DIY, str(y), v, "RLPPD25")
adhk = {2024: [30680710, 30937077, 31033267, 31939395], 2025: [32249330, 32640040, 32708400, 33838170]}
for y, vals in adhk.items():
    for q, v in enumerate(vals, 1):
        add("pdrb_adhk_q", DIY, f"{y}-Q{q}", round(v / 1e6, 3), "RLPPD25", "triliun Rp")
add("pdrb_adhb", DIY, "2025", 208.134, "RLPPD25", "triliun Rp")

# ---------------- Upah minimum (Rp) ----------------
for w, v in [(KOTA, 2655041.81), (SLM, 2466514.86), (BTL, 2360533.00), (KP, 2351239.85), (GK, 2330263.67)]:
    add("umk", w, "2025", v, "DETIK_UMK25")
for w, v in [(KOTA, 2827593), (SLM, 2624387), (BTL, 2509001), (KP, 2504520), (GK, 2468378)]:
    add("umk", w, "2026", v, "DETIK_UMK26")
add("ump", DIY, "2026", 2417495, "DETIK_UMK26")

# ---------------- Wilayah: penduduk, hotel, investasi ----------------
for w, v in [(KOTA, 415779), (SLM, 1135496), (BTL, 985142), (KP, 445318), (GK, 780806)]:
    add("penduduk", w, "2025", v, "RLPPD25", "Dukcapil 31 Des 2025")
for w, a, b in [(KP, 65, 66), (BTL, 385, 403), (GK, 156, 172), (SLM, 688, 722), (KOTA, 706, 707)]:
    add("hotel", w, "2024", a, "RLPPD25", "BPS DIY")
    add("hotel", w, "2025", b, "RLPPD25", "BPS DIY")
inv = {BTL: [687291289577, 727123007671, 754866711055], GK: [192264077359, None, 157247320860],
       KP: [242386898531, 192017314638, 527160044629], SLM: [3647986885097, 2291437554489, 4807950295325],
       KOTA: [926478850857, 867697831146, 2190491981313]}
for w, vals in inv.items():
    for y, v in zip((2023, 2024, 2025), vals):
        if v is not None:
            add("investasi", w, str(y), round(v / 1e9, 2), "RLPPD25", "miliar Rp; DPMPTSP DIY")

# ---------------- Pariwisata (tamu hotel per bulan 2025) ----------------
wisman = [12253 + 2573, 12090 + 2096, 7715 + 2168, 11476 + 4860, 16790 + 5317, 22353 + 5556,
          26507 + 9104, 25698 + 8811, 20448 + 6497, 18906 + 4839, 17204 + 2970, 15243 + 2869]
wisnus = [519018 + 197600, 415924 + 142043, 182943 + 77763, 435059 + 261098, 470887 + 256593,
          435558 + 260023, 478018 + 271381, 399467 + 226693, 371020 + 223078, 454458 + 231086,
          463059 + 229724, 563025 + 318734]
for m, (a, b) in enumerate(zip(wisman, wisnus), 1):
    add("wisman", DIY, f"2025-{m:02d}", a, "RLPPD25", "hotel bintang + nonbintang; Dinas Pariwisata DIY")
    add("wisnus", DIY, f"2025-{m:02d}", b, "RLPPD25", "hotel bintang + nonbintang; Dinas Pariwisata DIY")

out = Path(__file__).resolve().parents[1] / "data" / "indikator_diy.csv"
with out.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(f"{len(rows)} baris -> {out}")
