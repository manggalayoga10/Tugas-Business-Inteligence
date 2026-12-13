"""Tema visual khas Jawa–Ngayogyakarta: biru malam keraton, emas prada, coklat sogan,
motif kawung & parang, gunungan, serta siluet Tugu–Merapi–joglo (semua digambar
ulang sebagai SVG garis, tanpa gambar berhak cipta)."""
from __future__ import annotations

import base64
import html

# ---------------------------------------------------------------- palet
NAVY = "#0b1730"        # latar: biru malam
NAVY_2 = "#132440"      # permukaan kartu / grafik
EMAS = "#d9a93f"        # emas prada
EMAS_MUDA = "#f3d68a"
SOGAN = "#8a5a2b"       # coklat soga batik
GADUNG = "#2f8f6b"      # hijau gadung
BATA = "#b5452f"        # merah bata
NILA = "#3b4fa8"        # biru nila (indigo)
INK = "#efe6d2"         # teks utama (krem gading)
INK2 = "#b9ab8c"        # teks sekunder
GRID = "rgba(217,169,63,0.14)"

# kategori kab/kota (langkah mode gelap, tervalidasi CVD terhadap #132440)
WARNA_KAB = {
    "Kulon Progo": "#338ced",
    "Bantul": "#e76624",
    "Gunungkidul": "#00a888",
    "Sleman": "#d28e05",
    "Kota Yogyakarta": "#e24d8b",
    "DIY": EMAS_MUDA,
    "Indonesia": "#8f8f8f",
    "Perkotaan": "#338ced",
    "Perdesaan": "#e76624",
}
# ramp sekuensial satu hue (emas): gelap = kecil, terang = besar
RAMP = ["#3a2d12", "#5a4519", "#7d6020", "#a17c28", "#c49a35", "#e0b955", "#f5d68a"]


def _uri(svg: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


# ------------------------------------------------------------ motif SVG
KAWUNG = _uri(f"""<svg xmlns='http://www.w3.org/2000/svg' width='64' height='64' viewBox='0 0 64 64'>
<g fill='none' stroke='{EMAS}' stroke-opacity='0.10' stroke-width='1.2'>
<ellipse cx='32' cy='16' rx='9' ry='15'/><ellipse cx='32' cy='48' rx='9' ry='15'/>
<ellipse cx='16' cy='32' rx='15' ry='9'/><ellipse cx='48' cy='32' rx='15' ry='9'/>
<circle cx='32' cy='32' r='2.2'/><circle cx='0' cy='0' r='2.2'/><circle cx='64' cy='0' r='2.2'/>
<circle cx='0' cy='64' r='2.2'/><circle cx='64' cy='64' r='2.2'/></g></svg>""")

PARANG = _uri(f"""<svg xmlns='http://www.w3.org/2000/svg' width='28' height='14' viewBox='0 0 28 14'>
<path d='M0 14 C5 14 5 7 9 7 C13 7 13 0 18 0' fill='none' stroke='{EMAS}' stroke-width='1.6'/>
<path d='M10 14 C15 14 15 7 19 7 C23 7 23 0 28 0' fill='none' stroke='{EMAS}' stroke-opacity='.55' stroke-width='1.2'/>
<circle cx='4' cy='3' r='1.3' fill='{EMAS}'/></svg>""")

GUNUNGAN = f"""<svg viewBox='0 0 120 160' xmlns='http://www.w3.org/2000/svg' class='gunungan'>
<defs><linearGradient id='g' x1='0' y1='0' x2='0' y2='1'>
<stop offset='0' stop-color='{EMAS_MUDA}'/><stop offset='1' stop-color='{EMAS}'/></linearGradient></defs>
<g fill='none' stroke='url(#g)' stroke-width='2.2' stroke-linejoin='round' stroke-linecap='round'>
<path d='M60 4 C88 40 112 66 108 100 C105 128 86 146 60 152 C34 146 15 128 12 100 C8 66 32 40 60 4Z'/>
<path d='M60 22 C78 48 96 70 94 98 C92 120 78 134 60 138 C42 134 28 120 26 98 C24 70 42 48 60 22Z' stroke-opacity='.55'/>
<path d='M60 30 V112'/>
<path d='M60 50 C50 44 44 48 40 56 M60 50 C70 44 76 48 80 56'/>
<path d='M60 64 C47 58 38 64 34 74 M60 64 C73 58 82 64 86 74'/>
<path d='M60 80 C49 76 42 82 40 90 M60 80 C71 76 78 82 80 90'/>
<circle cx='40' cy='56' r='2'/><circle cx='80' cy='56' r='2'/><circle cx='34' cy='74' r='2'/><circle cx='86' cy='74' r='2'/>
<path d='M38 124 L60 108 L82 124 Z'/><path d='M44 124 V140 H76 V124'/><path d='M56 140 V130 H64 V140'/>
<path d='M60 152 V158'/></g></svg>"""

SKYLINE = f"""<svg viewBox='0 0 900 260' preserveAspectRatio='xMaxYMax meet' xmlns='http://www.w3.org/2000/svg'>
<defs><filter id='glow'><feGaussianBlur stdDeviation='2.2' result='b'/>
<feMerge><feMergeNode in='b'/><feMergeNode in='SourceGraphic'/></feMerge></filter></defs>
<g fill='none' stroke='{EMAS}' stroke-width='1.6' stroke-linejoin='round' filter='url(#glow)' opacity='.9'>
<!-- Merapi -->
<path d='M360 230 L470 120 C480 110 492 108 502 116 L520 128 C528 120 540 118 548 126 L660 230' />
<path d='M490 108 C480 92 496 84 488 70 C500 74 506 62 520 66 C514 80 530 86 518 100' stroke-opacity='.6'/>
<path d='M300 232 C340 222 380 228 420 224 C470 218 520 226 560 222 C610 218 660 228 720 226' stroke-opacity='.45'/>
<!-- Tugu Golong Gilig -->
<path d='M246 232 H306 M252 232 V220 H300 V232 M258 220 V206 H294 V220'/>
<path d='M262 206 L266 120 H286 L290 206'/>
<path d='M264 150 H288 M265 130 H287'/>
<path d='M266 120 L270 98 H282 L286 120 M270 98 L276 70 L282 98'/>
<circle cx='276' cy='66' r='4'/>
<!-- Joglo -->
<path d='M700 232 V176 M868 232 V176 M732 232 V182 M836 232 V182 M766 232 V186 M802 232 V186'/>
<path d='M684 178 L740 146 H828 L884 178 Z'/>
<path d='M740 146 L760 120 H808 L828 146'/>
<path d='M760 120 L772 104 H796 L808 120'/>
<path d='M676 232 H892'/>
</g></svg>"""


def peta_svg(geo: dict, lebar: int = 220, tinggi: int = 170) -> str:
    """Siluet peta DIY (emas) dari GeoJSON kab/kota."""
    xs, ys = [], []
    polys = []
    for f in geo["features"]:
        g = f["geometry"]
        for poly in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]):
            polys.append(poly[0])
            for x, y in poly[0]:
                xs.append(x)
                ys.append(y)
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    s = min((lebar - 10) / (x1 - x0), (tinggi - 10) / (y1 - y0))
    paths = []
    for ring in polys:
        if len(ring) < 8:
            continue
        d = "M" + " L".join(f"{5 + (x - x0) * s:.1f},{5 + (y1 - y) * s:.1f}" for x, y in ring) + "Z"
        paths.append(f"<path d='{d}'/>")
    return (f"<svg viewBox='0 0 {lebar} {tinggi}' xmlns='http://www.w3.org/2000/svg'>"
            f"<g fill='rgba(217,169,63,0.10)' stroke='{EMAS}' stroke-width='1.2' stroke-linejoin='round'>"
            + "".join(paths) + "</g></svg>")


def sparkline(nilai: list[float], warna: str, lebar: int = 120, tinggi: int = 34) -> str:
    if len(nilai) < 2:
        return ""
    lo, hi = min(nilai), max(nilai)
    rng = (hi - lo) or 1
    pts = [(i / (len(nilai) - 1) * (lebar - 4) + 2, tinggi - 3 - (v - lo) / rng * (tinggi - 6))
           for i, v in enumerate(nilai)]
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    lx, ly = pts[-1]
    return (f"<svg viewBox='0 0 {lebar} {tinggi}' width='{lebar}' height='{tinggi}'>"
            f"<polyline points='{d}' fill='none' stroke='{warna}' stroke-width='2' stroke-linejoin='round'/>"
            f"<circle cx='{lx:.1f}' cy='{ly:.1f}' r='3.5' fill='{warna}' stroke='{NAVY_2}' stroke-width='2'/></svg>")


# ------------------------------------------------------------------- CSS
CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Noto+Sans+Javanese:wght@500&display=swap');
html, body, [class*="css"], .stMarkdown, .stText, button, input, select, textarea {{
  font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif;
}}
.stApp {{
  background-color: {NAVY};
  background-image:
    radial-gradient(1200px 600px at 85% -10%, rgba(217,169,63,0.14), transparent 60%),
    radial-gradient(900px 500px at -10% 110%, rgba(59,79,168,0.25), transparent 60%),
    url("{KAWUNG}");
  background-attachment: fixed;
}}
header[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 1.6rem; max-width: 1440px; }}
h1, h2, h3 {{ font-family: 'Cormorant Garamond', serif !important; color: {EMAS_MUDA} !important; letter-spacing: .3px; }}
/* sidebar */
section[data-testid="stSidebar"] {{
  background: linear-gradient(180deg, #0e1d3b 0%, #0a1428 100%);
  border-right: 1px solid rgba(217,169,63,0.35);
}}
section[data-testid="stSidebar"]::after {{
  content: ""; position: absolute; top: 0; right: 0; width: 7px; height: 100%;
  background-image: url("{PARANG}"); background-size: 14px 7px; opacity: .55;
}}
.brand {{ text-align:center; padding: 6px 0 14px; }}
.brand .gunungan {{ width: 92px; filter: drop-shadow(0 0 12px rgba(217,169,63,.45)); }}
.brand .judul {{ font-family:'Cormorant Garamond',serif; font-size: 26px; color:{EMAS_MUDA}; line-height:1.05; margin-top:6px; }}
.brand .aksara {{ font-family:'Noto Sans Javanese',serif; color:{EMAS}; font-size:18px; margin-top:4px; }}
.brand .sub {{ color:{INK2}; font-size:12px; letter-spacing:2px; text-transform:uppercase; margin-top:2px; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label {{
  padding: 10px 12px; border-radius: 12px; margin: 3px 0; width: 100%;
  border: 1px solid transparent; transition: all .15s ease;
}}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{ background: rgba(217,169,63,0.08); }}
section[data-testid="stSidebar"] div[role="radiogroup"] label[data-selected="true"] {{
  background: linear-gradient(90deg, rgba(217,169,63,0.28), rgba(217,169,63,0.06));
  border-color: rgba(217,169,63,0.55); box-shadow: 0 0 18px rgba(217,169,63,.18);
}}
section[data-testid="stSidebar"] label[data-testid="stRadioOption"] > div > div:first-child:not([data-testid]) {{ display:none; }}
section[data-testid="stSidebar"] div[role="radiogroup"] p {{ font-size: 15px; color:{INK}; font-weight:500; }}
.motto {{ margin-top: 18px; padding: 14px; border-radius: 14px; text-align:center;
  border: 1px solid rgba(217,169,63,0.3); background: rgba(217,169,63,0.05); color:{INK2}; font-size: 12px; }}
.motto b {{ display:block; font-family:'Cormorant Garamond',serif; color:{EMAS_MUDA}; font-size:19px; font-style: italic; }}
/* ticker */
.ticker {{ display:flex; align-items:center; gap:14px; border-radius:16px; padding:10px 14px; margin-bottom:16px;
  background: rgba(19,36,64,0.75); border:1px solid rgba(217,169,63,0.35); backdrop-filter: blur(8px); overflow:hidden; }}
.ticker .lbl {{ flex: none; background: linear-gradient(135deg,{EMAS},{SOGAN}); color:#1b1206; font-weight:700;
  padding:7px 14px; border-radius:10px; font-size:14px; }}
.ticker .jalan {{ white-space:nowrap; overflow:hidden; flex:1; mask-image: linear-gradient(90deg, transparent, #000 4%, #000 96%, transparent); }}
.ticker .isi {{ display:inline-block; padding-left:100%; animation: jalan 75s linear infinite; color:{INK}; font-size:14px; }}
.ticker .isi span {{ margin-right: 46px; }}
.ticker .isi i {{ color:{EMAS}; font-style:normal; margin-right:6px; }}
@keyframes jalan {{ 0% {{ transform: translateX(0); }} 100% {{ transform: translateX(-100%); }} }}
@media (prefers-reduced-motion: reduce) {{ .ticker .isi {{ animation: none; padding-left: 0; }} }}
/* hero */
.hero {{ position:relative; border-radius:22px; padding:30px 34px; min-height: 230px; overflow:hidden;
  background: linear-gradient(115deg, rgba(11,23,48,0.96) 35%, rgba(19,36,64,0.65)), url("{KAWUNG}");
  border:1px solid rgba(217,169,63,0.45); box-shadow: 0 10px 40px rgba(0,0,0,.35), inset 0 0 60px rgba(217,169,63,.06); }}
.hero .langit {{ position:absolute; right:18px; bottom:14px; width:48%; height:92%; opacity:.9; pointer-events:none; }}
.hero > *:not(.langit):not(.bingkai) {{ position:relative; z-index:1; }}
.hero .bingkai {{ position:absolute; inset:10px; border:1px solid rgba(217,169,63,.25); border-radius:16px; pointer-events:none; }}
.hero .kecil {{ color:{EMAS}; letter-spacing:3px; text-transform:uppercase; font-size:12px; font-weight:600; }}
.hero h1 {{ font-size: 42px !important; margin: 6px 0 4px !important; line-height:1.05; padding:0 !important;
  text-shadow: 0 0 24px rgba(217,169,63,.35); max-width: 430px; }}
.hero p {{ color:{INK}; max-width: 470px; font-size:15px; margin: 8px 0 14px; }}
.pill {{ display:inline-block; padding:5px 12px; margin:0 6px 6px 0; border-radius:999px; font-size:12px;
  border:1px solid rgba(217,169,63,.45); color:{EMAS_MUDA}; background: rgba(217,169,63,.08); }}
.salam {{ border-radius:22px; padding:22px; height:100%; min-height:230px; text-align:center;
  background: rgba(19,36,64,0.8); border:1px solid rgba(217,169,63,0.35); }}
.salam .tgl {{ color:{INK2}; font-size:13px; }}
.salam .sugeng {{ font-family:'Cormorant Garamond',serif; font-size:28px; color:{EMAS_MUDA}; margin:2px 0; }}
.salam .aks {{ font-family:'Noto Sans Javanese',serif; color:{EMAS}; font-size:15px; }}
.salam svg {{ width: 88%; margin-top: 8px; filter: drop-shadow(0 0 10px rgba(217,169,63,.35)); }}
/* KPI */
.kpi {{ position:relative; border-radius:18px; padding:16px 16px 12px; min-height: 150px; overflow:hidden;
  background: linear-gradient(160deg, var(--c1), rgba(19,36,64,0.9) 70%);
  border:1px solid var(--c2); box-shadow: 0 0 22px var(--c3); }}
.kpi::before {{ content:""; position:absolute; top:0; left:0; right:0; height:6px; background-image:url("{PARANG}"); background-size:14px 7px; opacity:.6; }}
.kpi .lbl {{ color:{INK}; font-size:13px; font-weight:600; margin-top:4px; }}
.kpi .per {{ color:{INK2}; font-size:11px; }}
.kpi .val {{ font-family:'Cormorant Garamond',serif; font-size:36px; color:#fff8e6; font-weight:700; line-height:1.1; margin-top:2px; }}
.kpi .dl {{ font-size:12px; font-weight:600; }}
.kpi .naik-baik, .kpi .turun-baik {{ color:#5fd39a; }}
.kpi .naik-buruk, .kpi .turun-buruk {{ color:#ff8a7a; }}
.kpi .spark {{ position:absolute; right:10px; top:12px; opacity:.95; }}
.kpi .spark svg {{ width:78px; height:26px; }}
.kpi .lbl, .kpi .per {{ max-width: 58%; }}
/* kartu wadah */
div[data-testid="stVerticalBlockBorderWrapper"]:has(> div > div[data-testid="stVerticalBlock"]) {{
  background: rgba(19,36,64,0.72); border:1px solid rgba(217,169,63,0.28) !important; border-radius:18px !important;
  backdrop-filter: blur(6px);
}}
.judul-bagian {{ display:flex; align-items:center; gap:10px; margin: 8px 0 6px; }}
.judul-bagian .orn {{ width:26px; height:26px; }}
.judul-bagian h3 {{ margin:0 !important; padding:0 !important; font-size: 26px; }}
.sinyal {{ display:flex; gap:10px; align-items:flex-start; padding:9px 4px; border-bottom:1px dashed rgba(217,169,63,.18); }}
.sinyal .ik {{ font-size:18px; line-height:1.2; }}
.sinyal .t {{ color:{INK}; font-size:13.5px; font-weight:600; }}
.sinyal .s {{ color:{INK2}; font-size:12px; }}
.insight li {{ margin-bottom: 8px; color:{INK}; }}
.insight strong {{ color:{EMAS_MUDA}; }}
[data-testid="stCaptionContainer"], .stCaption {{ color:{INK2} !important; }}
a {{ color:{EMAS_MUDA} !important; }}
div[data-testid="stMetric"] {{ background: transparent; }}
.stSlider [data-baseweb="slider"] div[role="slider"] {{ background:{EMAS}; border-color:{EMAS}; }}
div[data-testid="stPlotlyChart"], .stPlotlyChart {{
  background: rgba(19,36,64,0.78); border:1px solid rgba(217,169,63,0.28); border-radius:18px; padding:10px 12px 4px;
  box-shadow: 0 6px 24px rgba(0,0,0,.25);
}}
div[data-testid="stDataFrame"] {{ border:1px solid rgba(217,169,63,0.28); border-radius:14px; }}
footer {{ visibility:hidden; }}
</style>
"""

ORNAMEN = f"""<svg class='orn' viewBox='0 0 26 26'><g fill='none' stroke='{EMAS}' stroke-width='1.4'>
<ellipse cx='13' cy='6.5' rx='3.6' ry='6'/><ellipse cx='13' cy='19.5' rx='3.6' ry='6'/>
<ellipse cx='6.5' cy='13' rx='6' ry='3.6'/><ellipse cx='19.5' cy='13' rx='6' ry='3.6'/></g></svg>"""


def judul(teks: str) -> str:
    return f"<div class='judul-bagian'>{ORNAMEN}<h3>{html.escape(teks)}</h3></div>"
