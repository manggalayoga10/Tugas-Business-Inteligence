"""Sistem desain v5 "Biru Keraton": bersih, terang, ramah pengguna.

Sidebar biru keraton solid dengan menu ber-ikon, kanvas abu kebiruan, kartu putih
bersudut lembut, satu keluarga huruf (Plus Jakarta Sans) dan Outfit untuk angka.
Identitas Jogja dijaga secukupnya: gunungan, motif kawung samar di sidebar,
aksen emas prada, dan foto budaya.
"""
from __future__ import annotations

import html
import math

import tema as TM

BIRU = "#1d4e89"
BIRU_TUA = "#0f2f5c"
BIRU_MUDA = "#e8f0fa"
EMAS = "#c9a23a"
KANVAS = "#f2f5fa"
TEKS = "#0f1e36"
REDUP = "#64748b"
GARIS = "#e4eaf2"
HIJAU, MERAH, KUNING = "#0f8a4f", "#d14343", "#b7791f"
ANGKA = "'Outfit', 'Plus Jakarta Sans', sans-serif"

_KAWUNG_PUTIH = TM._uri("""<svg xmlns='http://www.w3.org/2000/svg' width='64' height='64' viewBox='0 0 64 64'>
<g fill='none' stroke='#ffffff' stroke-opacity='0.06' stroke-width='1.2'>
<ellipse cx='32' cy='16' rx='9' ry='15'/><ellipse cx='32' cy='48' rx='9' ry='15'/>
<ellipse cx='16' cy='32' rx='15' ry='9'/><ellipse cx='48' cy='32' rx='15' ry='9'/></g></svg>""")

_KARTU = (f"background:#fff; border:1px solid {GARIS}; border-radius:20px;"
          "box-shadow: 0 1px 2px rgba(16,24,40,.04), 0 10px 28px rgba(16,24,40,.06);")

CSS = f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Outfit:wght@400;500;600&family=Noto+Sans+Javanese:wght@500&display=swap');
html, body, .stApp, .stMarkdown, button, input, select, textarea, [data-testid="stWidgetLabel"] {{
  font-family:'Plus Jakarta Sans', 'Segoe UI', sans-serif !important; }}
.stApp {{ background:{KANVAS} !important; color:{TEKS}; }}
header[data-testid="stHeader"] {{ background:transparent !important; }}
.block-container {{ padding:1.4rem 2.2rem 3rem !important; max-width:1480px; }}
h1, h2, h3, h4 {{ font-family:'Plus Jakarta Sans', sans-serif !important; color:{TEKS} !important; letter-spacing:-.2px; }}
p, li {{ color:{TEKS}; }}
a {{ color:{BIRU} !important; }}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {{ color:{REDUP} !important; }}
footer {{ visibility:hidden; }}

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"] {{ background:linear-gradient(180deg,{BIRU} 0%,{BIRU_TUA} 100%) !important;
  border-right:0 !important; }}
section[data-testid="stSidebar"] > div {{ background-image:url("{_KAWUNG_PUTIH}"); }}
section[data-testid="stSidebar"] * {{ color:#dbe6f5; }}
[data-testid="stSidebarCollapseButton"] svg, [data-testid="stSidebarHeader"] svg {{ color:#fff !important; fill:#fff; }}
.brand {{ display:flex; align-items:center; gap:12px; padding:2px 4px 18px; }}
.brand img {{ width:40px; filter:drop-shadow(0 2px 6px rgba(0,0,0,.25)); }}
.brand b {{ display:block; color:#fff !important; font-size:18px; font-weight:800; letter-spacing:.3px; }}
.brand span {{ color:#b9cbe5 !important; font-size:12px; }}
.sb-garis {{ border-top:1px dashed rgba(255,255,255,.25); margin:4px 0 14px; }}
.sb-lbl {{ color:#9fb6d8 !important; font-size:11px; font-weight:700; letter-spacing:1.6px; margin:6px 0 6px 6px; }}
section[data-testid="stSidebar"] div[role="radiogroup"], section[data-testid="stSidebar"] div[data-testid="stRadio"],
section[data-testid="stSidebar"] div[data-testid="stRadio"] > div {{ width:100% !important; gap:2px; }}
section[data-testid="stSidebar"] div[role="radiogroup"] {{ align-items:stretch !important; flex-direction:column; }}
section[data-testid="stSidebar"] div[role="radiogroup"] > div {{ width:100% !important; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label {{ width:calc(100% + 1.6rem) !important; padding:11px 14px;
  border-radius:14px 0 0 14px; margin:0; transition:background .15s; }}
section[data-testid="stSidebar"] label[data-testid="stRadioOption"] > div > div:first-child:not([data-testid]) {{ display:none; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{ background:rgba(255,255,255,.08); }}
section[data-testid="stSidebar"] div[role="radiogroup"] label p {{ color:#dbe6f5 !important; font-size:14.5px; font-weight:500; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label[data-selected="true"] {{ background:{KANVAS} !important; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label[data-selected="true"] p,
section[data-testid="stSidebar"] div[role="radiogroup"] label[data-selected="true"] span {{ color:{BIRU} !important; font-weight:700; }}
.sb-link a {{ display:block; padding:7px 8px; border-radius:10px; color:#dbe6f5 !important; text-decoration:none; font-size:13.5px; }}
.sb-link a:hover {{ background:rgba(255,255,255,.08); }}
.sb-istimewa {{ margin-top:18px; padding:14px; border-radius:16px; background:rgba(255,255,255,.07);
  border:1px solid rgba(255,255,255,.14); text-align:center; }}
.sb-istimewa .ak {{ font-family:'Noto Sans Javanese',serif; color:{EMAS} !important; font-size:17px; }}
.sb-istimewa b {{ color:#fff !important; display:block; font-size:14px; }}
.sb-istimewa i {{ color:#b9cbe5 !important; font-size:12px; }}
.sb-catatan {{ margin-top:12px; font-size:11px; color:#9fb6d8 !important; line-height:1.4; }}

/* ---------- kepala halaman ---------- */
.kepala5 {{ display:flex; align-items:flex-end; justify-content:space-between; gap:18px; margin:2px 0 18px; flex-wrap:wrap; }}
.kepala5 .crumb {{ color:{REDUP}; font-size:13px; font-weight:500; }}
.kepala5 h1 {{ font-size:32px !important; font-weight:800 !important; margin:2px 0 2px !important; padding:0 !important; }}
.kepala5 .sub {{ color:{REDUP}; font-size:14.5px; }}
.kepala5 .kanan {{ display:flex; gap:8px; flex-wrap:wrap; }}
.chip {{ display:inline-flex; align-items:center; gap:6px; padding:8px 14px; border-radius:999px; font-size:13px; font-weight:600;
  background:#fff; border:1px solid {GARIS}; color:{TEKS}; }}
.chip.biru {{ background:{BIRU}; border-color:{BIRU}; color:#fff; }}
.chip .dot {{ width:8px; height:8px; border-radius:50%; background:#22c55e; }}

/* ---------- kartu ---------- */
div[class*="st-key-kartu"] {{ {_KARTU} padding:20px 22px !important; }}
div[class*="st-key-kartu"] div[data-testid="stPlotlyChart"] {{ background:none !important; border:0 !important; box-shadow:none !important; padding:0 !important; }}
div[data-testid="stPlotlyChart"] {{ {_KARTU} padding:0; overflow:visible; }}
div[class*="st-key-utama"] {{ border-radius:20px; padding:22px 24px !important; color:#fff;
  background: linear-gradient(135deg, rgba(15,47,92,.94), rgba(29,78,137,.90)), url('{TM.FOTO}/kraton.jpg') center/cover;
  box-shadow: 0 14px 30px rgba(15,47,92,.28); }}
.kt {{ display:flex; justify-content:space-between; align-items:center; gap:10px; }}
.kt h4 {{ margin:0 !important; padding:0 !important; font-size:16px !important; font-weight:700 !important; }}
.kt .s {{ color:{REDUP}; font-size:12.5px; margin-top:2px; }}
.kt .ik {{ width:40px; height:40px; flex:none; border-radius:12px; display:flex; align-items:center; justify-content:center;
  background:{BIRU_MUDA}; color:{BIRU}; }}
.mi {{ font-family:'Material Symbols Rounded'; font-weight:normal; font-style:normal; font-size:22px; line-height:1;
  letter-spacing:normal; text-transform:none; white-space:nowrap; font-feature-settings:'liga'; -webkit-font-smoothing:antialiased; }}
.nilai {{ font-family:{ANGKA}; font-variant-numeric:lining-nums tabular-nums; font-weight:500; font-size:40px; line-height:1.1;
  color:{TEKS}; letter-spacing:-1px; margin-top:12px; }}
.nilai small {{ font-family:'Plus Jakarta Sans',sans-serif; font-size:15px; color:{REDUP}; letter-spacing:0; font-weight:500; }}
.badge {{ display:inline-flex; align-items:center; gap:4px; padding:3px 10px; border-radius:999px; font-size:12px; font-weight:700;
  font-family:{ANGKA}; }}
.badge.baik {{ background:#e3f6ec; color:{HIJAU}; }} .badge.buruk {{ background:#fde8e8; color:{MERAH}; }}
.badge.netral {{ background:{BIRU_MUDA}; color:{BIRU}; }}
.ket {{ color:{REDUP}; font-size:12.5px; margin-top:8px; }}
.ket b {{ color:{TEKS}; }}
div[class*="st-key-utama"] .kt h4, div[class*="st-key-utama"] .nilai, div[class*="st-key-utama"] .nilai small {{ color:#fff !important; }}
div[class*="st-key-utama"] .ket, div[class*="st-key-utama"] .kt .s {{ color:#c9d8ee !important; }}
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
.gauge .g-nilai {{ position:absolute; left:0; right:0; top:52%; font-family:{ANGKA}; font-size:40px; font-weight:500; color:{TEKS}; letter-spacing:-1px; }}
.gauge .g-ket {{ margin-top:4px; }}
.gauge .g-ket {{ color:{REDUP}; font-size:13px; }}
.bar-target {{ height:14px; border-radius:999px; background:{BIRU_MUDA}; margin-top:14px; overflow:hidden; }}
.bar-target span {{ display:block; height:100%; border-radius:999px;
  background:repeating-linear-gradient(135deg,{BIRU} 0 10px,#2c64a8 10px 20px); }}
.baris-ket {{ display:flex; justify-content:space-between; font-size:12.5px; color:{REDUP}; margin-top:8px; }}
.baris-ket b {{ color:{TEKS}; font-family:{ANGKA}; font-weight:500; }}
.stat-kiri .nilai {{ font-size:46px; margin-top:24px; }}

/* daftar peringatan */
.daftar .it {{ display:flex; align-items:center; gap:12px; padding:10px 12px; margin-top:8px; border-radius:14px;
  background:{KANVAS}; border:1px solid {GARIS}; }}
.daftar .av {{ width:36px; height:36px; flex:none; border-radius:50%; display:flex; align-items:center; justify-content:center;
  font-weight:800; font-size:13px; color:#fff; }}
.daftar .tx {{ flex:1; min-width:0; }}
.daftar .tx b {{ display:block; font-size:14px; color:{TEKS}; }}
.daftar .tx span {{ font-size:12.5px; color:{REDUP}; }}
.daftar .st {{ flex:none; padding:6px 12px; border-radius:999px; font-size:12px; font-weight:700; }}
.st.kritis {{ background:#fde8e8; color:{MERAH}; }} .st.waspada {{ background:#fdf1dc; color:{KUNING}; }}
.st.perhatian {{ background:{BIRU_MUDA}; color:{BIRU}; }}

/* temuan */
.temuan {{ {_KARTU} padding:16px 18px; height:100%; min-height:150px; }}
.temuan .tg {{ display:inline-block; font-size:11.5px; font-weight:700; color:{BIRU}; background:{BIRU_MUDA};
  padding:4px 10px; border-radius:999px; }}
.temuan p {{ font-size:13.5px; line-height:1.5; margin:10px 0 0 !important; color:{TEKS}; }}
.temuan strong {{ color:{BIRU}; }}

/* foto budaya */
.pusaka5 {{ position:relative; height:170px; border-radius:18px; overflow:hidden; background-size:cover; background-position:center;
  box-shadow:0 10px 24px rgba(16,24,40,.10); }}
.pusaka5::before {{ content:""; position:absolute; inset:0; background:linear-gradient(0deg, rgba(15,30,54,.88) 10%, transparent 65%); }}
.pusaka5 .cap {{ position:absolute; left:16px; right:16px; bottom:12px; }}
.pusaka5 b {{ color:#fff; font-size:15px; display:block; }} .pusaka5 span {{ color:#dbe6f5; font-size:12px; }}
.pusaka5.terang {{ background-color:#f3ede2; background-size:contain; background-repeat:no-repeat; }}
.pusaka5.tp {{ background-position:center 62%; }}

/* bagian & kontrol */
.bagian {{ display:flex; align-items:center; gap:10px; margin:10px 0 12px; }}
.bagian h3 {{ margin:0 !important; padding:0 !important; font-size:19px !important; font-weight:700 !important; }}
.bagian::before {{ content:""; width:5px; height:22px; border-radius:4px; background:linear-gradient({BIRU},{EMAS}); }}
div[data-testid="stSegmentedControl"] button, div[data-testid="stButtonGroup"] button {{ border-radius:999px !important; font-size:12.5px !important; }}
div[data-baseweb="select"] > div {{ background:#fff !important; border-radius:12px !important; border-color:{GARIS} !important; }}
.stSlider [data-baseweb="slider"] div[role="slider"] {{ background:{BIRU} !important; border-color:{BIRU} !important; }}
div[data-testid="stDataFrame"] {{ {_KARTU} padding:4px; }}
div[data-testid="stExpander"] details {{ background:#fff; border-radius:14px !important; border-color:{GARIS} !important; }}
div[data-testid="stMetricValue"] {{ font-family:{ANGKA} !important; font-weight:500; color:{TEKS}; }}
div[data-testid="stMetric"] {{ {_KARTU} padding:14px 18px; }}
.ikw-teks, .stMarkdown p {{ line-height:1.55; }}
</style>"""


def kepala(judul: str, sub: str, tanggal: str, crumb: str = "Dashboard Wilayah D.I. Yogyakarta") -> str:
    return (f"<div class='kepala5'><div><div class='crumb'>{crumb}</div><h1>{html.escape(judul)}</h1>"
            f"<div class='sub'>{sub}</div></div><div class='kanan'><span class='chip'>📅 {tanggal}</span>"
            f"<span class='chip biru'><span class='dot'></span>Data resmi BPS</span></div></div>")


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
        warna = f"rgb({int(120 - 90 * t)},{int(170 - 92 * t)},{int(235 - 98 * t)})" if isi else GARIS
        seg.append("<path d='M{:.1f} {:.1f} L{:.1f} {:.1f} L{:.1f} {:.1f} L{:.1f} {:.1f}Z' fill='{}' rx='3'/>"
                   .format(*p[0], *p[1], *p[2], *p[3], warna))
    return f"<svg viewBox='0 0 300 160'>{''.join(seg)}</svg>"
