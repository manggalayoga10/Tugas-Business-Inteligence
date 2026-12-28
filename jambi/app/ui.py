"""Sistem desain "Merah Angso Duo": tata letak dashboard DIY dengan palet Jambi.

Merah marun kain batik Jambi sebagai warna utama, emas songket sebagai aksen, hijau Batanghari
sebagai warna kedua. Plus Jakarta Sans untuk teks dan Outfit untuk angka.
"""
from __future__ import annotations

import html
import math

import ornamen as O

MARUN, MARUN_TUA, MARUN_MUDA = "#7a1f2e", "#4a0f1b", "#f9ece9"
EMAS, HIJAU_SUNGAI = "#c8962e", "#0f8f7e"
KANVAS, TEKS, REDUP, GARIS = "#f8f5f3", "#2a1a1d", "#75646a", "#ece3e0"
HIJAU, MERAH, KUNING = "#0f7a47", "#c62f2f", "#96610f"
ANGKA = "'Outfit', 'Plus Jakarta Sans', sans-serif"

# Tervalidasi aman buta warna untuk semua pasangan (validator palet skill dataviz, latar terang).
WARNA_ZONA = {"Barat (hulu)": "#0f8f7e", "Tengah": "#c0392f", "Timur (pesisir)": "#d99a12"}
WARNA_PILIH = ["#c0392f", "#0f8f7e", "#d99a12", "#6b57c8"]  # sorotan garis, maksimal 4 wilayah
ABU = "#cfc4c1"
RAMP = ["#e29c92", "#d27d75", "#bd5f5c", "#a54449", "#8a2e39", "#6d1c2a", "#4d0e1b"]
_MOTIF = O.MOTIF

_KARTU = (f"background:#fff; border:1px solid {GARIS}; border-radius:20px;"
          "box-shadow: 0 1px 2px rgba(42,20,24,.04), 0 10px 28px rgba(42,20,24,.06);")

CSS = f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Marcellus&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Outfit:wght@400;500;600&display=swap');
html, body, .stApp, .stMarkdown, button, input, select, textarea, [data-testid="stWidgetLabel"] {{
  font-family:'Plus Jakarta Sans', 'Segoe UI', sans-serif !important; }}
.stApp {{ background:{KANVAS} !important; color:{TEKS}; }}
header[data-testid="stHeader"] {{ background:transparent !important; }}
.block-container {{ padding:1.4rem 2.2rem 3rem !important; max-width:1480px; }}
h1, h2, h3, h4 {{ font-family:'Plus Jakarta Sans', sans-serif !important; color:{TEKS} !important; letter-spacing:-.2px; }}
p, li {{ color:{TEKS}; }}
a {{ color:{MARUN} !important; }}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {{ color:{REDUP} !important; opacity:1 !important; }}
footer {{ visibility:hidden; }}

/* ---------- sidebar: panel marun membulat, tab aktif putih menjorok ke kanvas ---------- */
section[data-testid="stSidebar"] {{ background:{KANVAS} !important; border-right:0 !important; }}
/* panel marun digambar oleh section::before agar isi sidebar tetap bisa digulir di layar pendek */
section[data-testid="stSidebar"]::before {{ content:""; position:absolute; top:14px; bottom:14px; left:14px; right:26px;
  border-radius:26px; z-index:0; pointer-events:none;
  background: url("{_MOTIF}"), linear-gradient(180deg, #932a3b 0%, {MARUN} 40%, {MARUN_TUA} 100%);
  box-shadow: 0 18px 40px rgba(74,15,27,.28); }}
div[data-testid="stSidebarContent"] {{ position:relative; z-index:1; background:transparent !important;
  overflow-y:auto !important; overflow-x:hidden !important; scrollbar-width:none; }}
div[data-testid="stSidebarContent"]::-webkit-scrollbar {{ display:none; }}
div[data-testid="stSidebarHeader"] {{ padding-right:44px !important; }}
div[data-testid="stSidebarUserContent"] {{ padding:0 48px 40px 36px !important; }}
section[data-testid="stSidebar"] * {{ color:#f6e6e2; }}
[data-testid="stSidebarCollapseButton"] svg, [data-testid="stSidebarHeader"] svg {{ color:#fff !important; fill:#fff; }}
.brand {{ display:flex; align-items:center; gap:12px; padding:0 2px 4px; }}
.brand .logo {{ width:54px; flex:none; line-height:0; filter:drop-shadow(0 2px 6px rgba(0,0,0,.25)); }}
.brand b {{ display:block; color:#fff !important; font-size:17px; font-weight:800; letter-spacing:.4px; line-height:1.1; white-space:nowrap; }}
.brand span {{ display:block; color:#ecd2cc !important; font-size:10px; font-weight:600; letter-spacing:1px; white-space:nowrap; }}
.sb-garis {{ border-top:2px dashed rgba(255,255,255,.55); margin:16px 2px; }}
.profil {{ display:flex; align-items:center; gap:14px; padding:0 2px; }}
.profil .av {{ width:62px; height:62px; flex:none; border-radius:50%; background:linear-gradient(180deg,#fff6e8,#f0d9b0);
  border:3px solid #fff; box-shadow:0 6px 14px rgba(0,0,0,.25); display:flex; align-items:flex-end; justify-content:center; overflow:hidden; }}
.profil .av svg {{ width:50px; }}
.profil b {{ display:block; color:#fff !important; font-size:15px; font-weight:700; }}
.profil .bintang {{ color:#f5c542 !important; font-size:19px; letter-spacing:1px; line-height:1.1; }}
.profil .bintang i {{ color:#ffffff !important; font-style:normal; }}
.profil small {{ display:block; color:#ecd2cc !important; font-size:10.5px; }}
section[data-testid="stSidebar"] div[role="radiogroup"], section[data-testid="stSidebar"] div[data-testid="stRadio"],
section[data-testid="stSidebar"] div[data-testid="stRadio"] > div {{ width:100% !important; gap:4px; overflow:visible !important; }}
section[data-testid="stSidebar"] div[role="radiogroup"] {{ align-items:stretch !important; flex-direction:column; }}
section[data-testid="stSidebar"] div[role="radiogroup"] > div {{ width:100% !important; overflow:visible !important; }}
section[data-testid="stSidebar"] div[data-testid="stElementContainer"]:has(div[data-testid="stRadio"]) {{ width:100% !important; }}
[data-testid="stSidebarResizeHandle"], section[data-testid="stSidebar"] > div:last-child:not([data-testid]) {{ background:transparent !important; border:0 !important; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label {{ position:relative; width:100% !important; padding:10px 16px;
  margin:0; border-radius:16px; transition:background .15s; }}
section[data-testid="stSidebar"] label[data-testid="stRadioOption"] > div > div:first-child:not([data-testid]) {{ display:none; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{ background:rgba(255,255,255,.08); }}
section[data-testid="stSidebar"] div[role="radiogroup"] label p {{ color:#fff !important; font-size:16.5px; font-weight:500; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label span[data-testid="stIconMaterial"] {{ font-size:23px !important; margin-right:8px; vertical-align:-5px; }}
/* tab aktif: putih, menjorok sampai kanvas, dengan lekuk di atas & bawah */
section[data-testid="stSidebar"] div[role="radiogroup"] label[data-selected="true"] {{ background:{KANVAS} !important;
  width:calc(100% + 72px) !important; margin-left:-4px; padding:16px 18px; border-radius:22px 0 0 22px;
  box-shadow:-30px 0 0 -14px {EMAS}; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label[data-selected="true"]::before,
section[data-testid="stSidebar"] div[role="radiogroup"] label[data-selected="true"]::after {{ content:""; position:absolute;
  right:26px; width:24px; height:24px; pointer-events:none; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label[data-selected="true"]::before {{ top:-24px;
  background:radial-gradient(circle at 0 0, transparent 23.5px, {KANVAS} 24px); }}
section[data-testid="stSidebar"] div[role="radiogroup"] label[data-selected="true"]::after {{ bottom:-24px;
  background:radial-gradient(circle at 0 100%, transparent 23.5px, {KANVAS} 24px); }}
section[data-testid="stSidebar"] div[role="radiogroup"] label[data-selected="true"] p,
section[data-testid="stSidebar"] div[role="radiogroup"] label[data-selected="true"] span {{ color:{MARUN_TUA} !important; font-weight:800; }}
/* tombol keluar: pil bergaris dengan panah dalam lingkaran */
div[class*="st-key-keluar"] {{ margin-top:22px; }}
div[class*="st-key-keluar"] button {{ width:auto !important; min-height:0 !important; padding:5px 6px 5px 26px !important;
  border-radius:999px !important; background:transparent !important; border:2px solid #f0cd84 !important; box-shadow:none !important; }}
div[class*="st-key-keluar"] button span[data-has-shortcut] {{ display:flex; align-items:center; flex-direction:row-reverse !important; gap:14px; }}
div[class*="st-key-keluar"] button p {{ color:#fff !important; font-size:16px !important; font-weight:500; letter-spacing:1px; }}
div[class*="st-key-keluar"] button span[data-testid="stIconMaterial"] {{ color:{MARUN_TUA} !important; background:#fff; border-radius:50%;
  font-size:20px !important; padding:3px; }}
div[class*="st-key-keluar"] button:hover {{ background:rgba(255,255,255,.1) !important; }}
.sb-catatan {{ margin-top:16px; font-size:10.5px; color:#dcb9b3 !important; line-height:1.4; }}

/* ---------- kepala halaman ---------- */
.kepala5 {{ display:flex; align-items:flex-end; justify-content:space-between; gap:18px; margin:2px 0 18px; flex-wrap:wrap; }}
.kepala5 .crumb {{ color:{REDUP}; font-size:13px; font-weight:500; }}
.kepala5 h1 {{ font-size:32px !important; font-weight:800 !important; margin:2px 0 2px !important; padding:0 !important; }}
.kepala5 .sub {{ color:{REDUP}; font-size:14.5px; }}
.kepala5 .kanan {{ display:flex; gap:8px; flex-wrap:wrap; }}
.chip {{ display:inline-flex; align-items:center; gap:6px; padding:8px 14px; border-radius:999px; font-size:13px; font-weight:600;
  background:#fff; border:1px solid {GARIS}; color:{TEKS}; }}
.chip.utama {{ background:{MARUN}; border-color:{MARUN}; color:#fff; }}
.chip .dot {{ width:8px; height:8px; border-radius:50%; background:#22c55e; }}

/* ---------- kartu ---------- */
div[class*="st-key-kartu"] {{ {_KARTU} padding:20px 22px !important; }}
div[class*="st-key-kartu"] div[data-testid="stPlotlyChart"] {{ background:none !important; border:0 !important; box-shadow:none !important; padding:0 !important; }}
div[data-testid="stPlotlyChart"] {{ {_KARTU} padding:0; overflow:visible; }}
div[class*="st-key-utama"] {{ border-radius:20px; padding:22px 24px !important; color:#fff;
  background: url("{_MOTIF}"), linear-gradient(135deg, {MARUN_TUA}, #932a3b);
  box-shadow: 0 14px 30px rgba(74,15,27,.28); }}
.kt {{ display:flex; justify-content:space-between; align-items:center; gap:10px; }}
.kt > div:first-child {{ min-width:0; }}
.kt h4 {{ margin:0 !important; padding:0 !important; font-size:16px !important; font-weight:700 !important; }}
.kt .s {{ color:{REDUP}; font-size:12.5px; margin-top:2px; }}
.kt .ik {{ width:40px; height:40px; flex:none; border-radius:12px; display:flex; align-items:center; justify-content:center;
  background:{MARUN_MUDA}; color:{MARUN}; }}
.mi {{ font-family:'Material Symbols Rounded'; font-weight:normal; font-style:normal; font-size:22px; line-height:1;
  letter-spacing:normal; text-transform:none; white-space:nowrap; font-feature-settings:'liga'; -webkit-font-smoothing:antialiased; }}
.nilai {{ font-family:{ANGKA}; font-variant-numeric:lining-nums tabular-nums; font-weight:500; font-size:clamp(30px, 2.6vw, 40px); line-height:1.1;
  color:{TEKS}; letter-spacing:-1px; margin-top:12px; }}
.nilai small {{ font-family:'Plus Jakarta Sans',sans-serif; font-size:15px; color:{REDUP}; letter-spacing:0; font-weight:500; }}
.badge {{ display:inline-flex; align-items:center; gap:4px; padding:3px 10px; border-radius:999px; font-size:12px; font-weight:700;
  font-family:{ANGKA}; }}
.badge.baik {{ background:#e3f6ec; color:{HIJAU}; }} .badge.buruk {{ background:#fde8e8; color:{MERAH}; }}
.badge.netral {{ background:#eee9e6; color:{REDUP}; }}
.ket {{ color:{REDUP}; font-size:12.5px; margin-top:8px; }}
.ket b {{ color:{TEKS}; }}
div[class*="st-key-utama"] .kt h4, div[class*="st-key-utama"] .nilai, div[class*="st-key-utama"] .nilai small {{ color:#fff !important; }}
div[class*="st-key-utama"] .ket, div[class*="st-key-utama"] .kt .s {{ color:#f0d9d4 !important; }}
div[class*="st-key-utama"] .ket b {{ color:#fff !important; }}
div[class*="st-key-utama"] .kt .ik {{ background:rgba(255,255,255,.14); color:#fff; }}
div[class*="st-key-utama"] .badge.baik {{ background:rgba(255,255,255,.16); color:#a7f3c9; }}
.pita {{ display:flex; height:12px; border-radius:999px; overflow:hidden; margin-top:14px; gap:2px; background:#fff; }}
.pita span {{ display:block; height:100%; }}
.legenda {{ display:flex; flex-wrap:wrap; gap:6px 14px; margin-top:10px; font-size:12px; color:{REDUP}; }}
.legenda i {{ display:inline-block; width:9px; height:9px; border-radius:3px; margin-right:5px; vertical-align:middle; }}
.legenda b {{ color:{TEKS}; font-family:{ANGKA}; font-weight:500; }}
.gauge {{ text-align:center; margin-top:6px; }}
.gauge svg {{ width:100%; max-width:300px; }}
.gauge {{ position:relative; }}

.gauge .g-ket {{ margin-top:4px; }}
.gauge .g-ket {{ color:{REDUP}; font-size:13px; }}
.bar-target {{ height:14px; border-radius:999px; background:{MARUN_MUDA}; margin-top:14px; overflow:hidden; }}
.bar-target span {{ display:block; height:100%; border-radius:999px;
  background:repeating-linear-gradient(135deg,{MARUN} 0 10px,#98303f 10px 20px); }}
.baris-ket {{ display:flex; justify-content:space-between; font-size:12.5px; color:{REDUP}; margin-top:8px; }}
.baris-ket b {{ color:{TEKS}; font-family:{ANGKA}; font-weight:500; }}
.stat-kiri .nilai {{ font-size:46px; margin-top:24px; }}

/* daftar peringatan */
.daftar .it {{ display:flex; align-items:center; gap:12px; padding:10px 12px; margin-top:8px; border-radius:14px;
  background:{KANVAS}; border:1px solid {GARIS}; }}
.daftar .av {{ width:40px; height:40px; flex:none; border-radius:50%; display:flex; align-items:center; justify-content:center;
  font-weight:800; font-size:11px; color:#fff; }}
.daftar .tx {{ flex:1; min-width:0; }}
.daftar .tx b {{ display:block; font-size:14px; color:{TEKS}; }}
.daftar .tx span {{ font-size:12.5px; color:{REDUP}; }}
.daftar .st {{ flex:none; padding:6px 12px; border-radius:999px; font-size:12px; font-weight:700; }}
.st.kritis {{ background:#fde8e8; color:{MERAH}; }} .st.waspada {{ background:#fdf1dc; color:{KUNING}; }}
.st.perhatian {{ background:#e2f3f0; color:#0a6257; }}

div[class*="st-key-kartu_ew"] [data-testid="stPopover"] {{ margin-top:10px; }}
/* temuan */
.temuan {{ {_KARTU} padding:16px 18px; height:100%; min-height:158px; }}
.temuan .tg {{ display:inline-block; font-size:11.5px; font-weight:700; color:{MARUN}; background:{MARUN_MUDA};
  padding:4px 10px; border-radius:999px; }}
.temuan p {{ font-size:13.5px; line-height:1.5; margin:10px 0 0 !important; color:{TEKS}; }}
.temuan strong {{ color:{MARUN}; }}

/* ilustrasi budaya */
.budaya {{ border-radius:18px; overflow:hidden; background:{MARUN_TUA}; height:100%; box-shadow:0 10px 24px rgba(42,20,24,.10); }}
.budaya svg {{ display:block; width:100%; height:auto; aspect-ratio:320/190; }}
.budaya .cap {{ padding:12px 16px 16px; min-height:96px; }}
.budaya b {{ color:#fff; font-size:15px; display:block; }} .budaya span {{ color:#f5e3de; font-size:12px; line-height:1.45; display:block; margin-top:2px; }}

/* hero */
.hero {{ position:relative; min-height:204px; border-radius:24px; overflow:hidden; margin:0 0 18px; box-shadow:0 16px 34px rgba(74,15,27,.24); }}
.hero > svg {{ position:absolute; inset:0; width:100%; height:100%; }}
.hero::after {{ content:""; position:absolute; inset:0; background:linear-gradient(90deg, rgba(51,8,15,.93) 0%, rgba(51,8,15,.74) 38%, transparent 66%); }}
.hero .isi {{ position:relative; z-index:1; padding:26px 30px; width:min(50%, 620px); }}
.hero .crumb {{ color:#f0cd84; font-size:13px; font-weight:600; }}
.hero h1 {{ color:#fff !important; font-size:33px !important; font-weight:800 !important; margin:4px 0 6px !important; padding:0 !important; line-height:1.12; }}
.hero .sub {{ color:#f5e3de; font-size:14.5px; line-height:1.5; max-width:300px; }}
.hero .kanan {{ display:flex; gap:8px; margin-top:14px; flex-wrap:wrap; }}
@media (max-width:760px) {{ .hero .isi {{ width:100%; padding:22px; }} .hero .sub {{ max-width:none; }} .hero::after {{ background:rgba(51,8,15,.72); }} }}

/* tabel rapor */
.rapor {{ width:100%; border-collapse:collapse; font-size:13.5px; margin-top:10px; }}
.rapor th {{ text-align:right; color:{REDUP}; font-weight:600; font-size:12px; padding:8px 10px; border-bottom:1px solid {GARIS}; }}
.rapor td {{ text-align:right; padding:9px 10px; border-bottom:1px solid {GARIS}; font-family:{ANGKA}; font-variant-numeric:tabular-nums; }}
.rapor th, .rapor td {{ border-left:0 !important; border-right:0 !important; border-top:0 !important; white-space:nowrap; }}
.rapor.padat td, .rapor.padat th {{ padding:7px 6px; font-size:13px; }} .rapor.padat {{ margin:0; }}
.rapor th:first-child, .rapor td:first-child {{ text-align:left; font-family:'Plus Jakarta Sans',sans-serif; }}
.rapor td small {{ color:{REDUP}; font-family:'Plus Jakarta Sans',sans-serif; display:block; }}
.pk {{ display:inline-block; min-width:44px; text-align:center; padding:3px 8px; border-radius:999px; font-weight:600; background:#f1ebe9; color:{TEKS}; }}
.pk.atas {{ background:#e3f6ec; color:{HIJAU}; }} .pk.bawah {{ background:#fde8e8; color:{MERAH}; }}

/* bagian & kontrol */
.bagian {{ display:flex; align-items:center; gap:10px; margin:10px 0 12px; }}
.bagian h3 {{ margin:0 !important; padding:0 !important; font-size:19px !important; font-weight:700 !important; }}
.bagian::before {{ content:""; width:5px; height:22px; border-radius:4px; background:linear-gradient({MARUN},{EMAS}); }}
div[data-testid="stSegmentedControl"] button, div[data-testid="stButtonGroup"] button {{ border-radius:999px !important; font-size:12.5px !important; }}
div[data-baseweb="select"] > div {{ background:#fff !important; border-radius:12px !important; border-color:{GARIS} !important; }}
.stSlider [data-baseweb="slider"] div[role="slider"] {{ background:{MARUN} !important; border-color:{MARUN} !important; }}
div[data-testid="stDataFrame"] {{ {_KARTU} padding:0; box-sizing:border-box; overflow:hidden; }}
div[data-testid="stExpander"] details {{ background:#fff; border-radius:14px !important; border-color:{GARIS} !important; }}
div[data-testid="stMetricValue"] {{ font-family:{ANGKA} !important; font-weight:500; color:{TEKS}; }}
div[data-testid="stMetric"] {{ {_KARTU} padding:14px 18px; }}
.ikw-teks, .stMarkdown p {{ line-height:1.55; }}
</style>"""


def kepala(judul: str, sub: str, tanggal: str, crumb: str = "Dashboard Wilayah Provinsi Jambi") -> str:
    return (f"<div class='kepala5'><div><div class='crumb'>{crumb}</div><h1>{html.escape(judul)}</h1>"
            f"<div class='sub'>{sub}</div></div><div class='kanan'><span class='chip'>{tanggal}</span>"
            f"<span class='chip utama'><span class='dot'></span>Data resmi BPS</span></div></div>")


def hero(judul: str, sub: str, tanggal: str) -> str:
    return (f"<div class='hero'>{O.HERO}<div class='isi'><div class='crumb'>Dashboard Wilayah Provinsi Jambi</div>"
            f"<h1>{html.escape(judul)}</h1><div class='sub'>{sub}</div><div class='kanan'><span class='chip'>{tanggal}</span>"
            f"<span class='chip utama'><span class='dot'></span>Data resmi BPS</span></div></div></div>")


def judul_kartu(judul: str, sub: str = "", ikon: str = "") -> str:
    ik = f"<div class='ik'><span class='mi'>{ikon}</span></div>" if ikon else ""
    s = f"<div class='s'>{sub}</div>" if sub else ""
    return f"<div class='kt'><div><h4>{html.escape(judul)}</h4>{s}</div>{ik}</div>"


def bagian(teks: str) -> str:
    return f"<div class='bagian'><h3>{html.escape(teks)}</h3></div>"


def badge(teks: str, kelas: str) -> str:
    return f"<span class='badge {kelas}'>{teks}</span>"


def gauge(frac: float, n: int = 26) -> str:
    """Busur bersegmen (setengah lingkaran) seperti acuan; frac 0..1."""
    cx, cy, r1, r2 = 150, 150, 92, 132
    seg = []
    for i in range(n):
        a0 = math.pi * (1 - i / n) - 0.014
        a1 = math.pi * (1 - (i + 1) / n) + 0.014
        p = [(cx + r2 * math.cos(a0), cy - r2 * math.sin(a0)), (cx + r2 * math.cos(a1), cy - r2 * math.sin(a1)),
             (cx + r1 * math.cos(a1), cy - r1 * math.sin(a1)), (cx + r1 * math.cos(a0), cy - r1 * math.sin(a0))]
        isi = (i + 0.5) / n <= frac
        t = i / max(n - 1, 1)
        warna = f"rgb({int(226 - 104 * t)},{int(156 - 125 * t)},{int(146 - 100 * t)})" if isi else GARIS
        seg.append("<path d='M{:.1f} {:.1f} L{:.1f} {:.1f} L{:.1f} {:.1f} L{:.1f} {:.1f}Z' fill='{}' rx='3'/>"
                   .format(*p[0], *p[1], *p[2], *p[3], warna))
    return f"<svg viewBox='0 0 300 160'>{''.join(seg)}</svg>"


def gauge_angka(frac: float, teks: str) -> str:
    """Gauge dengan angka di dalam SVG agar ikut menyesuaikan ukuran kartu (tidak menabrak keterangan)."""
    svg = gauge(frac)
    return svg.replace("</svg>", f"<text x='150' y='150' text-anchor='middle' font-family=\"Outfit, sans-serif\" "
                                 f"font-size='46' font-weight='500' fill='{TEKS}'>{teks}</text></svg>")


def lintasan(waktu: list[float], nilai: list[float], label: list[str], target: float = 5.0) -> str:
    """Kartu lebar 'mewah': area emas lintasan kemiskinan Jambi, garis sasaran, titik penting (SVG + label HTML)."""
    x0, x1 = min(waktu), max(waktu)
    lo, hi = min(min(nilai), target) - 0.6, max(nilai) + 0.5
    X = [(w - x0) / (x1 - x0) * 100 for w in waktu]
    Y = [(hi - v) / (hi - lo) * 100 for v in nilai]
    garis = " ".join(f"{x:.2f},{y:.2f}" for x, y in zip(X, Y))
    area = f"0,100 {garis} 100,100"
    yt = (hi - target) / (hi - lo) * 100
    puncak = max(range(len(nilai)), key=lambda i: (nilai[i], -i))
    titik = ""
    for i, kls in ((0, "awal"), (puncak, "puncak"), (len(nilai) - 1, "akhir")):
        titik += (f"<div class='lt-dot {kls}' style='left:{X[i]:.2f}%;top:{Y[i]:.2f}%'>"
                  f"<span>{label[i]}<b>{str(f'{nilai[i]:.2f}').replace('.', ',')}%</b></span></div>")
    tahun = "".join(f"<span style='left:{(t - x0) / (x1 - x0) * 100:.2f}%'>{t}</span>"
                    for t in range(int(x0) + (int(x0) % 2), int(x1) + 1, 2))
    turun = str(f"{nilai[0] - nilai[-1]:.2f}").replace(".", ",")
    return f"""<div class='lintasan'><div class='lt-kiri'><div class='lt-lbl'>LINTASAN KEMISKINAN JAMBI</div>
<div class='lt-big'>−{turun}<small> poin</small></div>
<div class='lt-sub'>{label[0]} {str(f'{nilai[0]:.2f}').replace('.', ',')}% → {label[-1]} {str(f'{nilai[-1]:.2f}').replace('.', ',')}%.
Sempat naik ke puncak {str(f'{nilai[puncak]:.2f}').replace('.', ',')}% pada {label[puncak]}.</div></div>
<div class='lt-plot'><svg viewBox='0 0 100 100' preserveAspectRatio='none'>
<defs><linearGradient id='ltg' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='{EMAS}' stop-opacity='.45'/>
<stop offset='1' stop-color='{EMAS}' stop-opacity='0'/></linearGradient></defs>
<polygon points='{area}' fill='url(#ltg)'/>
<line x1='0' x2='100' y1='{yt:.2f}' y2='{yt:.2f}' stroke='#ffffff' stroke-opacity='.45' stroke-dasharray='1.2 1.2' vector-effect='non-scaling-stroke'/>
<polyline points='{garis}' fill='none' stroke='#f0cd84' stroke-width='2.4' stroke-linejoin='round' vector-effect='non-scaling-stroke'/></svg>
<div class='lt-target' style='top:{yt:.2f}%'>sasaran nasional 2029: 5%</div>{titik}<div class='lt-thn'>{tahun}</div></div></div>"""


CSS_LINTASAN = f"""<style>
.lintasan {{ position:relative; display:flex; gap:28px; min-height:202px; box-sizing:border-box; padding:22px 26px 20px; border-radius:20px;
  overflow:hidden; color:#fff; border:1px solid rgba(200,150,46,.55);
  background: radial-gradient(600px 200px at 85% 0%, rgba(200,150,46,.22), transparent 60%),
    linear-gradient(135deg, #33080f 0%, {MARUN_TUA} 45%, {MARUN} 100%);
  box-shadow: 0 16px 34px rgba(74,15,27,.30), inset 0 1px 0 rgba(255,255,255,.08); }}
.lintasan::before {{ content:""; position:absolute; inset:0; background-image:url("{_MOTIF}"); background-size:56px; opacity:.9; pointer-events:none; }}
.lintasan::after {{ content:""; position:absolute; left:26px; right:26px; top:0; height:3px; border-radius:0 0 3px 3px;
  background:linear-gradient(90deg, transparent, {EMAS}, transparent); }}
.lt-kiri {{ position:relative; flex:0 0 31%; min-width:170px; }}
@media (max-width:1300px) {{ .lt-dot.awal span {{ display:none; }} }}
.lt-lbl {{ font-size:11px; font-weight:700; letter-spacing:2px; color:{EMAS}; }}
.lt-big {{ font-family:{ANGKA}; font-size:clamp(32px, 3vw, 44px); font-weight:500; letter-spacing:-1px; line-height:1.1; margin-top:8px; color:#fff; }}
.lt-big small {{ font-family:'Plus Jakarta Sans',sans-serif; font-size:15px; color:#f0d9d4; letter-spacing:0; }}
.lt-sub {{ font-size:12.5px; line-height:1.5; color:#f0d9d4; margin-top:6px; }}
.lt-plot {{ position:relative; flex:1; margin:18px 8px 20px 0; }}
.lt-plot svg {{ position:absolute; inset:0; width:100%; height:100%; overflow:visible; }}
.lt-target {{ position:absolute; left:2px; transform:translateY(-120%); font-size:10.5px; color:#f5e3de; opacity:.8; }}
.lt-dot {{ position:absolute; width:11px; height:11px; margin:-5.5px 0 0 -5.5px; border-radius:50%; background:#f0cd84;
  box-shadow:0 0 0 3px rgba(240,205,132,.25), 0 0 12px rgba(240,205,132,.7); }}
.lt-dot span {{ position:absolute; bottom:15px; left:50%; transform:translateX(-50%); white-space:nowrap; font-size:10.5px;
  color:#f0d9d4; text-align:center; line-height:1.2; }}
.lt-dot span b {{ display:block; font-family:{ANGKA}; font-size:14px; font-weight:600; color:#fff; }}
.lt-dot.awal span {{ left:0; transform:none; }} .lt-dot.akhir span {{ left:auto; right:0; transform:none; }}
.lt-dot.akhir {{ width:13px; height:13px; margin:-6.5px 0 0 -6.5px; background:#fff; box-shadow:0 0 0 4px rgba(200,150,46,.55), 0 0 16px rgba(240,205,132,.9); }}
.lt-thn {{ position:absolute; left:0; right:0; bottom:-20px; height:14px; }}
.lt-thn span {{ position:absolute; transform:translateX(-50%); font-size:10.5px; color:#d9aaa4; }}
div[class*="st-key-lintasan"] {{ padding:0 !important; }}
</style>"""
