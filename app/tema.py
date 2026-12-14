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
INK = "#13294b"         # teks utama (biru tinta) - tema terang "pendhapa enjing"
INK2 = "#56657f"        # teks sekunder
GRID = "rgba(19,41,75,0.08)"
BIRU = "#1d4e89"        # biru keraton (warna utama)
BIRU_TUA = "#0f2a52"
EMAS_TUA = "#a8781c"    # emas yang terbaca di latar terang
SURF = "#ffffff"        # permukaan grafik (dipakai juga sebagai celah antar-mark)
ANGKA = "'Outfit', 'Plus Jakarta Sans', sans-serif"  # font angka

# kategori kab/kota (langkah mode terang, tervalidasi CVD terhadap #ffffff;
# kontras < 3:1 untuk 4 warna -> grafik memakai label langsung / tooltip / tabel)
WARNA_KAB = {
    "Kulon Progo": "#257de0",
    "Bantul": "#f47230",
    "Gunungkidul": "#00b894",
    "Sleman": "#f2a600",
    "Kota Yogyakarta": "#ee7fac",
    "DIY": BIRU_TUA,
    "Indonesia": "#8f8f8f",
    "Perkotaan": "#257de0",
    "Perdesaan": "#f47230",
}
# ramp sekuensial satu hue (biru): terang = kecil, gelap = besar
RAMP = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]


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


# =================================================================== v2: nuansa sakral
def _wayang(x: float, flip: bool = False, skala: float = 1.0, warna: str = EMAS, tanah: float = 250) -> str:
    """Siluet wayang kulit bergaya (kepala bermahkota, lengan panjang bertuding, kain dodot, gapit)."""
    t = f"translate({x},{tanah - 250 * skala}) scale({-skala if flip else skala},{skala})"
    lubang = "".join(f"<circle cx='{cx}' cy='{cy}' r='1.4' fill='{NAVY}'/>" for cx, cy in
                     [(0, 112), (-4, 122), (4, 122), (0, 132), (-6, 142), (6, 142), (0, 152), (-3, 170), (3, 170), (0, 186)])
    return f"""<g transform='{t}'>
<path d='M0 214 V250' stroke='{warna}' stroke-width='2'/>
<path d='M-10 60 C-14 44 -6 30 4 26 C6 18 12 14 18 18 C14 24 16 30 12 34 C18 38 18 46 14 54 L6 64 Z' fill='{warna}'/>
<path d='M2 60 C10 62 14 70 12 80 L22 84 L10 88 C6 92 2 94 -2 92 Z' fill='{warna}'/>
<path d='M-8 92 C-16 96 -18 110 -16 128 L-20 200 L-34 214 L30 214 L18 196 L16 130 C18 112 14 98 6 92 Z' fill='{warna}'/>
<path d='M-14 104 C-34 120 -44 140 -52 166 L-58 176' stroke='{warna}' stroke-width='5' fill='none' stroke-linecap='round'/>
<path d='M-58 176 L-70 236' stroke='{warna}' stroke-width='1.6'/>
<path d='M12 102 C34 96 52 82 70 62 L78 56' stroke='{warna}' stroke-width='5' fill='none' stroke-linecap='round'/>
<path d='M78 56 L96 120' stroke='{warna}' stroke-width='1.6'/>
<path d='M-34 214 C-20 222 18 222 30 214' fill='none' stroke='{warna}' stroke-width='2'/>
{lubang}</g>"""


HERO_SCENE = f"""<svg viewBox='0 0 900 300' preserveAspectRatio='xMaxYMax slice' xmlns='http://www.w3.org/2000/svg'>
<defs>
<linearGradient id='langit' x1='0' y1='0' x2='0' y2='1'>
<stop offset='0' stop-color='#0b1730'/><stop offset='.5' stop-color='#2a2347'/>
<stop offset='.8' stop-color='#8a4b2a'/><stop offset='1' stop-color='#d9a93f'/></linearGradient>
<radialGradient id='surya' cx='.72' cy='.86' r='.32'><stop offset='0' stop-color='#f3d68a' stop-opacity='.85'/>
<stop offset='1' stop-color='#f3d68a' stop-opacity='0'/></radialGradient>
<linearGradient id='emas' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='{EMAS_MUDA}'/><stop offset='1' stop-color='#a77a22'/></linearGradient>
</defs>
<rect width='900' height='300' fill='url(#langit)'/>
<rect width='900' height='300' fill='url(#surya)'/>
<g fill='#f3d68a' opacity='.7'>{"".join(f"<circle cx='{x}' cy='{y}' r='{r}'/>" for x, y, r in [(520,30,1),(600,58,1.3),(660,22,1),(740,40,1.2),(820,18,1),(870,56,1.3),(560,90,.9),(700,84,.8)])}</g>
<path d='M500 250 L650 118 C658 110 668 108 676 114 L690 126 C696 120 706 118 712 124 L880 250Z' fill='#1a1630'/>
<path d='M650 118 C658 110 668 108 676 114 L690 126 C696 120 706 118 712 124' fill='none' stroke='{EMAS}' stroke-width='1.4' opacity='.85'/>
<g fill='#120f22' stroke='{EMAS}' stroke-width='1.2' transform='translate(560,0)'>
<path d='M20 250 V214 H200 V250Z'/>
<path d='M4 216 L50 186 H170 L216 216Z'/>
<path d='M50 186 L72 168 H148 L170 186Z'/>
<path d='M72 168 L88 156 H132 L148 168Z'/>
<path d='M44 250 V220 M76 250 V220 M110 250 V220 M144 250 V220 M176 250 V220' fill='none'/>
<path d='M0 250 H220' fill='none'/>
</g>
<g fill='url(#emas)' transform='translate(160,36)'>
<path d='M676 214 H724 V204 H716 V190 H684 V204 H676Z'/>
<path d='M688 190 L692 108 H708 L712 190Z'/>
<path d='M692 108 L695 88 H705 L708 108Z M695 88 L700 64 L705 88Z'/>
<circle cx='700' cy='60' r='5'/>
</g>
<rect y='250' width='900' height='50' fill='#0b1324'/>
<path d='M0 250 H900' stroke='{EMAS}' stroke-width='1.5'/>
<g>{_wayang(560, False, .62, tanah=262)}{_wayang(800, True, .62, tanah=262)}</g>
</svg>"""

SEGEL = f"""<svg viewBox='0 0 120 150' xmlns='http://www.w3.org/2000/svg'>
<defs><radialGradient id='sg' cx='.4' cy='.35' r='.7'><stop offset='0' stop-color='#fff1bf'/>
<stop offset='.5' stop-color='{EMAS}'/><stop offset='1' stop-color='#7a5414'/></radialGradient></defs>
<path d='M40 92 L28 146 L48 134 L60 150 L62 96Z M80 92 L92 146 L72 134 L60 150 L58 96Z' fill='#7a1f1f' stroke='{EMAS}' stroke-width='1.5'/>
<g transform='translate(60,58)'>
{"".join(f"<path d='M0 -52 L8 -40 L0 -30 L-8 -40Z' fill='url(#sg)' transform='rotate({a})'/>" for a in range(0, 360, 30))}
<circle r='38' fill='url(#sg)' stroke='#fff1bf' stroke-width='1.5'/>
<circle r='30' fill='none' stroke='#7a5414' stroke-width='1.2' stroke-dasharray='2 3'/>
<text y='-4' text-anchor='middle' font-family='Cormorant Garamond,serif' font-size='13' font-weight='700' fill='#3b2608'>ISTIMEWA</text>
<text y='12' text-anchor='middle' font-family='Noto Sans Javanese,serif' font-size='11' fill='#3b2608'>ꦆꦱ꧀ꦠꦶꦩꦺꦮ</text>
</g></svg>"""


def _ikon(isi: str) -> str:
    return (f"<svg viewBox='0 0 48 48' width='46' height='46' fill='none' stroke='{EMAS_MUDA}' stroke-width='2' "
            f"stroke-linecap='round' stroke-linejoin='round'>{isi}</svg>")


IKON = {
    # siluet peta / penduduk
    "penduduk": _ikon("<path d='M6 30 L14 22 L20 26 L28 14 L34 20 L42 18 L40 32 L30 40 L16 38Z'/><circle cx='24' cy='27' r='3'/>"),
    # lumbung padi (kemiskinan / kesejahteraan)
    "lumbung": _ikon("<path d='M8 22 L24 8 L40 22Z'/><path d='M12 22 V40 H36 V22'/><path d='M20 40 V30 H28 V40'/>"
                     "<path d='M16 16 L32 16'/>"),
    # blangkon (modal manusia)
    "blangkon": _ikon("<path d='M8 30 C8 16 40 16 40 30 Z'/><path d='M8 30 H40'/><path d='M36 26 C44 26 44 36 36 36'/>"
                      "<path d='M16 22 C20 20 28 20 32 22'/>"),
    # topeng (budaya / wisata)
    "topeng": _ikon("<path d='M10 12 C18 6 30 6 38 12 C40 26 34 40 24 42 C14 40 8 26 10 12Z'/>"
                    "<path d='M16 22 C18 20 21 20 22 22 M26 22 C27 20 30 20 32 22'/><path d='M20 32 C22 34 26 34 28 32'/>"
                    "<path d='M24 8 V14'/>"),
    # caping (pekerjaan)
    "caping": _ikon("<path d='M4 32 L24 12 L44 32 Z'/><path d='M14 32 C14 36 34 36 34 32'/><path d='M24 12 V8'/>"),
    # kendhi / timbangan (ketimpangan)
    "timbang": _ikon("<path d='M24 8 V40 M14 40 H34 M10 14 H38'/><path d='M10 14 L4 26 H16Z M38 14 L32 26 H44Z'/>"),
}

SUDUT = _uri(f"""<svg xmlns='http://www.w3.org/2000/svg' width='34' height='34' viewBox='0 0 34 34'>
<g fill='none' stroke='{EMAS}' stroke-width='1.3'><path d='M2 32 V2 H32'/><path d='M6 28 V6 H28' stroke-opacity='.6'/>
<path d='M6 6 C12 6 14 10 14 14 C10 14 6 12 6 6Z' fill='{EMAS}' fill-opacity='.35'/><circle cx='18' cy='18' r='1.6' fill='{EMAS}'/></g></svg>""")

TUMPAL = _uri(f"""<svg xmlns='http://www.w3.org/2000/svg' width='24' height='12' viewBox='0 0 24 12'>
<path d='M0 12 L12 0 L24 12' fill='{EMAS}' fill-opacity='.22' stroke='{EMAS}' stroke-width='1'/>
<circle cx='12' cy='8' r='1.3' fill='{EMAS}'/></svg>""")

CSS2 = f"""
<style>
.topbar {{ display:flex; align-items:center; gap:16px; padding:12px 20px; margin:-6px 0 14px; border-radius:18px;
  background: linear-gradient(90deg, rgba(11,23,48,.95), rgba(26,22,48,.92)); border:1px solid rgba(217,169,63,.45);
  box-shadow: 0 8px 30px rgba(0,0,0,.35); position:relative; overflow:hidden; }}
.topbar::after {{ content:""; position:absolute; left:0; right:0; bottom:0; height:12px; background-image:url("{TUMPAL}");
  background-size:24px 12px; opacity:.7; }}
.topbar .lg svg {{ width:46px; height:60px; filter: drop-shadow(0 0 10px rgba(217,169,63,.5)); }}
.topbar .t1 {{ font-family:'Cinzel','Cormorant Garamond',serif; font-weight:700; letter-spacing:2px; color:{EMAS_MUDA}; font-size:22px; line-height:1.1; }}
.topbar .t2 {{ color:{INK}; font-size:14px; }}
.topbar .t3 {{ color:{EMAS}; font-size:12.5px; font-style:italic; font-family:'Cormorant Garamond',serif; font-size:16px; }}
.topbar .kanan {{ margin-left:auto; text-align:right; color:{INK2}; font-size:12.5px; }}
.topbar .kanan b {{ color:{EMAS_MUDA}; font-size:13px; display:block; }}
.badge-tugas {{ display:inline-block; margin-top:4px; padding:3px 10px; border-radius:999px; border:1px solid rgba(217,169,63,.5);
  color:{EMAS_MUDA}; font-size:11px; }}
.hero2 {{ position:relative; border-radius:20px; overflow:hidden; height:300px; border:2px solid rgba(217,169,63,.75);
  box-shadow: 0 0 0 5px rgba(11,23,48,1), 0 0 0 6px rgba(217,169,63,.35), 0 14px 40px rgba(0,0,0,.45); }}
.hero2 .scene {{ position:absolute; inset:0; }}
.hero2 .scene svg {{ width:100%; height:100%; }}
.hero2 .teks {{ position:relative; z-index:2; padding:28px 34px; width:56%; height:100%;
  background: linear-gradient(90deg, rgba(11,23,48,.95) 62%, rgba(11,23,48,0)); }}
.hero2 .teks h1 {{ font-family:'Cinzel','Cormorant Garamond',serif !important; font-size:28px !important; line-height:1.15;
  letter-spacing:1.5px; margin:0 0 8px !important; padding:0 !important; text-transform:uppercase;
  background: linear-gradient(180deg,#fff1bf,{EMAS}); -webkit-background-clip:text; -webkit-text-fill-color:transparent; }}
.hero2 .teks .s1 {{ color:{INK}; font-size:15px; }}
.hero2 .teks .s2 {{ color:{EMAS_MUDA}; font-family:'Cormorant Garamond',serif; font-style:italic; font-size:16px; margin-top:4px; }}
.hero2 .sudut, .kartu-sakral .sudut {{ position:absolute; width:34px; height:34px; background-image:url("{SUDUT}"); z-index:3; }}
.sudut.tl {{ top:6px; left:6px; }} .sudut.tr {{ top:6px; right:6px; transform:scaleX(-1); }}
.sudut.bl {{ bottom:6px; left:6px; transform:scaleY(-1); }} .sudut.br {{ bottom:6px; right:6px; transform:scale(-1,-1); }}
.salam2 {{ position:relative; border-radius:20px; padding:22px 20px; height:300px;
  background: radial-gradient(circle at 80% 30%, rgba(217,169,63,.18), transparent 55%), rgba(19,36,64,.9);
  border:1px solid rgba(217,169,63,.45); }}
.salam2 .tgl {{ color:{INK2}; font-size:13px; }}
.salam2 .sg {{ font-family:'Cormorant Garamond',serif; font-size:27px; max-width:68%; color:{EMAS_MUDA}; line-height:1.05; margin-top:8px; }}
.salam2 .aks {{ font-family:'Noto Sans Javanese',serif; color:{EMAS}; font-size:16px; }}
.salam2 .ket {{ color:{INK}; font-size:13px; margin-top:10px; max-width:58%; }}
.salam2 .segel {{ position:absolute; right:12px; top:48px; width:84px; filter: drop-shadow(0 6px 14px rgba(0,0,0,.5)); }}
.kpi2 {{ position:relative; border-radius:18px; padding:16px; height:168px; display:flex; gap:12px;
  background: linear-gradient(160deg, rgba(217,169,63,.16), rgba(19,36,64,.92) 65%); border:1px solid rgba(217,169,63,.5); }}
.kpi2::after {{ content:""; position:absolute; left:10px; right:10px; bottom:0; height:6px; background-image:url("{PARANG}");
  background-size:14px 7px; opacity:.45; }}
.kpi2 .ik {{ flex:none; width:54px; height:54px; border-radius:14px; display:flex; align-items:center; justify-content:center;
  background: radial-gradient(circle, rgba(217,169,63,.28), rgba(217,169,63,.05)); border:1px solid rgba(217,169,63,.4); }}
.kpi2 .lbl {{ color:{INK}; font-weight:700; font-size:14px; line-height:1.2; }}
.kpi2 .val {{ font-family:'Cormorant Garamond',serif; color:#fff4d6; font-size:34px; font-weight:700; line-height:1.1; margin-top:4px; }}
.kpi2 .val small {{ font-family:'Plus Jakarta Sans',sans-serif; font-size:13px; color:{INK2}; font-weight:500; }}
.kpi2 .dl {{ font-size:12px; font-weight:600; }}
.kpi2 .per {{ font-size:11.5px; color:{INK2}; }}
.kpi2 .naik-baik, .kpi2 .turun-baik {{ color:#5fd39a; }} .kpi2 .naik-buruk, .kpi2 .turun-buruk {{ color:#ff8a7a; }}
.lini {{ position:relative; padding-left:22px; }}
.lini::before {{ content:""; position:absolute; left:7px; top:6px; bottom:6px; width:2px; background: linear-gradient({EMAS}, rgba(217,169,63,.1)); }}
.lini .it {{ position:relative; display:flex; justify-content:space-between; gap:10px; padding:8px 0; border-bottom:1px dashed rgba(217,169,63,.15); }}
.lini .it::before {{ content:"◆"; position:absolute; left:-21px; top:8px; color:{EMAS}; font-size:12px; }}
.lini .j {{ color:{INK}; font-weight:600; font-size:13.5px; }} .lini .w {{ color:{INK2}; font-size:12px; }}
.lini .tag {{ flex:none; align-self:center; font-size:11px; padding:3px 9px; border-radius:8px; color:{EMAS_MUDA};
  border:1px solid rgba(217,169,63,.5); background: rgba(217,169,63,.1); }}
div.stButton > button {{ width:100%; min-height:56px; white-space:normal; border-radius:14px; border:1px solid rgba(217,169,63,.45);
  background: linear-gradient(160deg, rgba(217,169,63,.14), rgba(19,36,64,.95)); color:{INK}; font-weight:600; }}
div.stButton > button:hover {{ border-color:{EMAS}; color:{EMAS_MUDA}; box-shadow:0 0 16px rgba(217,169,63,.3); }}
.menu-lbl {{ color:{EMAS}; font-size:11px; letter-spacing:2.5px; font-weight:700; margin:10px 0 4px 4px; }}
.tautan a {{ display:block; padding:8px 12px; border-radius:10px; color:{INK} !important; text-decoration:none; font-size:14px; }}
.tautan a:hover {{ background: rgba(217,169,63,.08); }}
.istimewa {{ text-align:center; margin-top:18px; }}
.istimewa svg {{ width:96px; filter: drop-shadow(0 0 14px rgba(217,169,63,.5)); }}
.istimewa .t {{ font-family:'Cinzel','Cormorant Garamond',serif; color:{EMAS_MUDA}; font-size:19px; line-height:1.15; font-weight:700; letter-spacing:1px; }}
.istimewa .s {{ color:{INK2}; font-size:11px; font-style:italic; margin-top:4px; }}
.ticker .lbl {{ font-family:'Cinzel',serif; letter-spacing:1px; }}
</style>
"""
CSS = CSS.replace("family=Noto+Sans+Javanese:wght@500", "family=Noto+Sans+Javanese:wght@500&family=Cinzel:wght@600;700")

# ---------------------------------------------------------------- v3: foto & animasi pembuka
FOTO = "app/static"  # disajikan oleh server.enableStaticServing

CSS3 = f"""<style>
.hero2.foto {{ background: url('{FOTO}/kraton.jpg') right 30% / cover no-repeat; }}
.hero2.foto .teks {{ width:60%; background: linear-gradient(90deg, rgba(11,23,48,.97) 70%, rgba(11,23,48,.6) 88%, rgba(11,23,48,0)); }}
.hero2.foto::after {{ content:""; position:absolute; inset:0; z-index:1; pointer-events:none;
  background: linear-gradient(0deg, rgba(11,23,48,.55), transparent 40%), radial-gradient(circle at 85% 20%, rgba(243,214,138,.18), transparent 45%); }}
.salam2 .topeng {{ position:absolute; right:14px; top:42px; width:96px; height:138px; border-radius:48px 48px 10px 10px;
  background: url('{FOTO}/topeng.jpg') center 35% / cover; border:2px solid {EMAS};
  box-shadow: 0 0 0 4px rgba(11,23,48,.9), 0 0 0 5px rgba(217,169,63,.45), 0 10px 24px rgba(0,0,0,.5); }}
.salam2 .segel {{ right:33px; top:160px; width:62px; z-index:2; }}
.salam2 .ket {{ max-width:54%; }}
.istimewa img {{ width:118px; filter: drop-shadow(0 0 14px rgba(217,169,63,.45)); }}
.pusaka {{ position:relative; height:230px; border-radius:18px; overflow:hidden; border:1px solid rgba(217,169,63,.55);
  background-size:cover; background-position:center; }}
.pusaka::before {{ content:""; position:absolute; inset:0; background: linear-gradient(0deg, rgba(11,23,48,.96) 18%, rgba(11,23,48,.15) 62%, transparent); }}
.pusaka .cap {{ position:absolute; left:16px; right:16px; bottom:12px; }}
.pusaka .cap b {{ display:block; font-family:'Cinzel','Cormorant Garamond',serif; color:{EMAS_MUDA}; font-size:17px; letter-spacing:1px; }}
.pusaka .cap span {{ color:{INK}; font-size:12.5px; line-height:1.35; display:block; }}
.pusaka .cap i {{ color:{INK2}; font-size:11px; }}
.pusaka.tp {{ background-position:center 62%; }}
.pusaka.terang {{ background-color:#f3ede2; background-size:contain; background-repeat:no-repeat; background-position:center 20%; }}

/* ---------- animasi pembuka "Sugeng Rawuh" ---------- */
.rawuh {{ position:fixed; inset:0; z-index:2147483000; display:flex; align-items:center; justify-content:center;
  background: radial-gradient(circle at 50% 42%, rgba(19,36,64,.55), rgba(5,10,22,.97) 70%),
              url('{FOTO}/kraton.jpg') center / cover;
  animation: rw-keluar 1s ease-in 5.2s forwards; }}
.rawuh::before {{ content:""; position:absolute; inset:0; background-image:url("{KAWUNG}"); background-size:64px; opacity:.10; }}
.rawuh .tirai {{ position:absolute; top:0; bottom:0; width:50%; background: linear-gradient(90deg,#07101f,#0b1730);
  border-right:2px solid {EMAS}; animation: rw-tirai 1.4s cubic-bezier(.7,0,.3,1) .25s forwards; }}
.rawuh .tirai.ka {{ right:0; border-right:0; border-left:2px solid {EMAS}; transform-origin:right;
  background: linear-gradient(270deg,#07101f,#0b1730); animation-name: rw-tirai-ka; }}
.rawuh .isi {{ position:relative; text-align:center; animation: rw-isi-keluar .8s ease-in 4.6s forwards; }}
.rawuh .gun {{ width:150px; opacity:0; filter: drop-shadow(0 0 22px rgba(217,169,63,.75));
  animation: rw-gun 1.6s cubic-bezier(.2,.8,.2,1) .9s forwards, rw-nafas 2.4s ease-in-out 2.5s infinite; }}
.rawuh .h {{ font-family:'Cinzel','Cormorant Garamond',serif; font-weight:700; font-size:64px; letter-spacing:8px; line-height:1;
  margin-top:14px; background: linear-gradient(180deg,#fff3c4,{EMAS} 70%); -webkit-background-clip:text; -webkit-text-fill-color:transparent;
  opacity:0; animation: rw-naik 1.1s ease-out 1.9s forwards; }}
.rawuh .aks {{ font-family:'Noto Sans Javanese',serif; color:{EMAS}; font-size:30px; margin-top:6px; opacity:0;
  animation: rw-naik 1s ease-out 2.4s forwards; }}
.rawuh .garis {{ height:2px; width:0; margin:14px auto; background: linear-gradient(90deg, transparent, {EMAS}, transparent);
  animation: rw-garis 1.2s ease-out 2.6s forwards; }}
.rawuh .s {{ font-family:'Cormorant Garamond',serif; font-style:italic; color:{INK}; font-size:24px; opacity:0;
  animation: rw-naik 1s ease-out 3s forwards; }}
.rawuh .s b {{ font-style:normal; font-family:'Cinzel',serif; color:{EMAS_MUDA}; letter-spacing:2px; }}
.rawuh .k {{ color:{INK2}; font-size:13px; letter-spacing:3px; margin-top:12px; opacity:0; animation: rw-naik 1s ease-out 3.4s forwards; }}
@keyframes rw-tirai {{ to {{ transform: translateX(-100%); }} }}
@keyframes rw-tirai-ka {{ to {{ transform: translateX(100%); }} }}
@keyframes rw-gun {{ from {{ opacity:0; transform: scale(.4) translateY(30px); }} to {{ opacity:1; transform:none; }} }}
@keyframes rw-nafas {{ 50% {{ filter: drop-shadow(0 0 38px rgba(243,214,138,.95)); }} }}
@keyframes rw-naik {{ from {{ opacity:0; transform: translateY(18px); letter-spacing:14px; }} to {{ opacity:1; transform:none; }} }}
@keyframes rw-garis {{ to {{ width:420px; }} }}
@keyframes rw-isi-keluar {{ to {{ opacity:0; transform: scale(1.08); }} }}
@keyframes rw-keluar {{ to {{ opacity:0; visibility:hidden; }} }}
@media (prefers-reduced-motion: reduce) {{ .rawuh {{ display:none; }} }}
</style>"""

INTRO = f"""<style>section[data-testid="stSidebar"], header[data-testid="stHeader"] {{ animation: rw-sb 1.2s ease-out 5.3s both; }}
@keyframes rw-sb {{ from {{ opacity:0; visibility:hidden; }} to {{ opacity:1; visibility:visible; }} }}</style><div class='rawuh'><div class='tirai'></div><div class='tirai ka'></div><div class='isi'>
<img class='gun' src='{FOTO}/gunungan.png' alt='gunungan'>
<div class='h'>Sugeng Rawuh</div><div class='aks'>ꦱꦸꦒꦼꦁꦫꦮꦸꦃ</div><div class='garis'></div>
<div class='s'>ing Dashboard Wilayah <b>Daerah Istimewa Yogyakarta</b></div>
<div class='k'>JOGJA INKLUSIF · DATA BPS</div></div></div>"""

# ---------------------------------------------------------------- v4: tema terang "Pendhapa Enjing"
# Kaca putih lembut di atas latar gading-biru, aksen biru keraton & emas prada.
KAWUNG_TERANG = _uri("""<svg xmlns='http://www.w3.org/2000/svg' width='72' height='72' viewBox='0 0 64 64'>
<g fill='none' stroke='#1d4e89' stroke-opacity='0.07' stroke-width='1.1'>
<ellipse cx='32' cy='16' rx='9' ry='15'/><ellipse cx='32' cy='48' rx='9' ry='15'/>
<ellipse cx='16' cy='32' rx='15' ry='9'/><ellipse cx='48' cy='32' rx='15' ry='9'/>
<circle cx='32' cy='32' r='2.2' fill='#a8781c' fill-opacity='.10' stroke='none'/></g></svg>""")

_KACA = "background: rgba(255,255,255,.74); backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);"
_GARIS = "border:1px solid rgba(29,78,137,.12)"
_BAYANG = "box-shadow: 0 1px 2px rgba(15,42,82,.05), 0 10px 30px rgba(15,42,82,.08)"

CSS4 = f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700&display=swap');
.stApp {{ background-color:#eef3f9 !important;
  background-image: radial-gradient(1100px 600px at 100% -10%, rgba(217,169,63,.16), transparent 60%),
    radial-gradient(900px 600px at -10% 100%, rgba(29,78,137,.14), transparent 60%),
    linear-gradient(160deg, #f7f3ea 0%, #eef3f9 45%, #e6eef8 100%), url("{KAWUNG_TERANG}") !important;
  background-blend-mode: normal, normal, multiply, normal; background-attachment: fixed; }}
.stApp, .stMarkdown p, li {{ color:{INK}; }}
h1, h2, h3 {{ color:{BIRU_TUA} !important; }}
a {{ color:{BIRU} !important; }}

/* angka: Outfit, lining & tabular agar rapi dan mudah dibaca */
.kpi2 .val, .kpi .val, .lini .j, .sinyal .s, div[data-testid="stMetricValue"], .angka {{
  font-family:{ANGKA} !important; font-variant-numeric: lining-nums tabular-nums; }}
div[data-testid="stMetricValue"] {{ color:{BIRU_TUA} !important; font-weight:600; letter-spacing:-.5px; }}

/* sidebar kaca terang */
section[data-testid="stSidebar"] {{ {_KACA} background: rgba(255,255,255,.62) !important;
  border-right:1px solid rgba(29,78,137,.10) !important; }}
section[data-testid="stSidebar"]::after {{ opacity:.35; }}
section[data-testid="stSidebar"] div[role="radiogroup"] p {{ color:{INK} !important; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{ background: rgba(29,78,137,.06); }}
section[data-testid="stSidebar"] div[role="radiogroup"] label[data-selected="true"] {{
  background: linear-gradient(135deg, {BIRU}, #2c6cb5) !important; border-color: rgba(168,120,28,.55) !important;
  box-shadow: 0 8px 20px rgba(29,78,137,.28) !important; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label[data-selected="true"] p {{ color:#fff !important; font-weight:600; }}
.menu-lbl {{ color:{EMAS_TUA} !important; }}
.tautan a {{ color:{INK} !important; }} .tautan a:hover {{ background: rgba(29,78,137,.06) !important; }}
.istimewa {{ margin:20px 6px 0; padding:16px 10px 14px; border-radius:20px;
  background: radial-gradient(circle at 50% 30%, #1d4e89, #0f2a52 75%); border:1px solid rgba(168,120,28,.6);
  box-shadow: 0 12px 28px rgba(15,42,82,.25); }}
.istimewa .t {{ color:{EMAS_MUDA} !important; }} .istimewa .s {{ color:#cfd9ea !important; }}

/* bilah atas, ticker */
.topbar {{ {_KACA} {_GARIS}; {_BAYANG}; background: rgba(255,255,255,.78) !important; }}
.topbar::after {{ opacity:.45 !important; }}
.topbar .t1 {{ color:{BIRU_TUA} !important; }} .topbar .t2 {{ color:{INK} !important; }}
.topbar .t3 {{ color:{EMAS_TUA} !important; }} .topbar .kanan {{ color:{INK2} !important; }}
.topbar .kanan b {{ color:{BIRU} !important; }}
.topbar .lg svg {{ filter:none !important; }}
.badge-tugas {{ color:{BIRU} !important; border-color: rgba(29,78,137,.3) !important; background: rgba(29,78,137,.05); }}
.ticker {{ {_KACA} {_GARIS} !important; {_BAYANG}; }}
.ticker .isi, .ticker .isi span {{ color:{INK} !important; }} .ticker .isi i {{ color:{EMAS_TUA} !important; }}
.ticker .lbl {{ background: linear-gradient(135deg, {BIRU}, {BIRU_TUA}) !important; color:#fff !important;
  border:1px solid rgba(168,120,28,.6); }}

/* hero foto: lapis biru keraton, teks terang */
.hero2 {{ border:1px solid rgba(168,120,28,.65) !important; box-shadow: 0 0 0 5px rgba(255,255,255,.75), 0 0 0 6px rgba(168,120,28,.3),
  0 18px 40px rgba(15,42,82,.22) !important; }}
.hero2.foto .teks {{ background: linear-gradient(90deg, rgba(15,42,82,.95) 62%, rgba(15,42,82,.55) 85%, rgba(15,42,82,0)) !important; }}
.hero2.foto::after {{ background: linear-gradient(0deg, rgba(15,42,82,.45), transparent 40%) !important; }}
.hero2 .teks .s1 {{ color:#eef3fb !important; }} .hero2 .teks .s2 {{ color:{EMAS_MUDA} !important; }}
.hero2 .pill {{ color:{EMAS_MUDA} !important; border-color: rgba(243,214,138,.5) !important; background: rgba(255,255,255,.08) !important; }}

/* kartu salam, KPI */
.salam2 {{ {_KACA} {_GARIS} !important; {_BAYANG};
  background: radial-gradient(circle at 85% 25%, rgba(217,169,63,.20), transparent 50%), rgba(255,255,255,.76) !important; }}
.salam2 .tgl {{ color:{INK2} !important; }} .salam2 .sg {{ color:{BIRU_TUA} !important; font-weight:700; }}
.salam2 .aks {{ color:{EMAS_TUA} !important; }} .salam2 .ket {{ color:{INK} !important; }}
.salam2 .ket b {{ font-family:{ANGKA}; color:{BIRU}; }}
.salam2 .topeng {{ box-shadow: 0 0 0 4px #fff, 0 0 0 5px rgba(168,120,28,.45), 0 10px 22px rgba(15,42,82,.25) !important; }}
.kpi2 {{ {_KACA} {_GARIS} !important; {_BAYANG}; height:172px !important;
  background: linear-gradient(160deg, rgba(255,255,255,.92), rgba(240,245,252,.78)) !important; }}
.kpi2::after {{ opacity:.35 !important; }}
.kpi2 .ik {{ background: linear-gradient(145deg, {BIRU}, {BIRU_TUA}) !important; border:1px solid rgba(168,120,28,.6) !important;
  box-shadow: 0 6px 14px rgba(29,78,137,.25); }}
.kpi2 .ik svg * {{ stroke:{EMAS_MUDA} !important; }}
.kpi2 .lbl {{ color:{INK2} !important; font-weight:600; font-size:13.5px; }}
.kpi2 .val {{ color:{BIRU_TUA} !important; font-size:38px !important; font-weight:600 !important; letter-spacing:-1px; line-height:1.05 !important; }}
.kpi2 .val small {{ color:{INK2} !important; letter-spacing:0; font-size:15px !important; }}
.kpi2 .per {{ color:{INK2} !important; }}
.kpi2 .naik-baik, .kpi2 .turun-baik {{ color:#0f7a43 !important; }} .kpi2 .naik-buruk, .kpi2 .turun-buruk {{ color:#c0392b !important; }}

/* kartu wadah & grafik */
div[data-testid="stVerticalBlockBorderWrapper"]:has(> div > div[data-testid="stVerticalBlock"]) {{
  {_KACA} {_GARIS} !important; {_BAYANG}; }}
div[data-testid="stVerticalBlock"]:has(> div[data-testid="stElementContainer"]:first-child .judul-bagian) {{
  {_KACA} {_GARIS} !important; {_BAYANG}; border-radius:18px !important; padding:14px 16px !important; }}
div[data-testid="stElementContainer"]:has(> div.stButton), div.stButton {{ width:100% !important; }}
div[data-testid="stPlotlyChart"], .stPlotlyChart {{ {_KACA} {_GARIS} !important; {_BAYANG} !important; }}
div[data-testid="stDataFrame"] {{ {_GARIS} !important; background:#fff; }}

/* judul bagian sebagai kartu */
.judul-bagian {{ display:inline-flex !important; align-items:center; gap:10px; padding:8px 18px 8px 12px; margin:6px 0 10px !important;
  border-radius:14px; background: linear-gradient(135deg, rgba(255,255,255,.95), rgba(232,240,250,.9));
  border:1px solid rgba(29,78,137,.14); border-left:4px solid {EMAS_TUA}; {_BAYANG}; }}
.judul-bagian h3 {{ color:{BIRU_TUA} !important; font-weight:700 !important; font-size:22px !important; }}
.judul-bagian .orn {{ width:22px !important; height:22px !important; }}
.kepala {{ display:flex; align-items:center; gap:14px; padding:14px 22px; margin:4px 0 16px; border-radius:18px;
  background: linear-gradient(120deg, {BIRU_TUA}, {BIRU} 70%, #2c6cb5); border:1px solid rgba(168,120,28,.6);
  box-shadow: 0 12px 28px rgba(15,42,82,.22); position:relative; overflow:hidden; }}
.kepala::after {{ content:""; position:absolute; inset:0; background-image:url("{KAWUNG}"); background-size:56px; opacity:.5; pointer-events:none; }}
.kepala .orn {{ width:34px; height:34px; flex:none; }}
.kepala h3, .kepala h3 * {{ color:#fff !important; }}
.kepala h3 {{ margin:0 !important; padding:0 !important; font-size:30px !important; color:#fff !important; }}
.kepala p {{ margin:0 !important; color:#d6e2f3 !important; font-size:14px; }}

/* daftar & tombol */
.lini::before {{ background: linear-gradient({EMAS_TUA}, rgba(168,120,28,.1)) !important; }}
.lini .it {{ border-bottom-color: rgba(29,78,137,.10) !important; }}
.lini .it::before {{ color:{EMAS_TUA} !important; }}
.lini .j {{ color:{INK} !important; font-weight:600; }} .lini .w {{ color:{INK2} !important; }}
.lini .tag {{ color:{BIRU} !important; border-color: rgba(29,78,137,.25) !important; background: rgba(29,78,137,.06) !important; }}
.sinyal {{ border-bottom-color: rgba(29,78,137,.10) !important; }}
.sinyal .t {{ color:{INK} !important; }} .sinyal .s {{ color:{INK2} !important; }}
.insight li {{ color:{INK} !important; }} .insight strong {{ color:{BIRU} !important; }}
div.stButton > button {{ {_KACA} {_GARIS} !important; color:{BIRU_TUA} !important; {_BAYANG};
  background: linear-gradient(160deg, #ffffff, #edf3fb) !important; }}
div.stButton > button:hover {{ border-color:{BIRU} !important; color:{BIRU} !important; box-shadow: 0 8px 22px rgba(29,78,137,.2) !important; }}
div.stButton > button p {{ color:inherit !important; }}
.pusaka {{ {_BAYANG}; border-color: rgba(168,120,28,.55) !important; }}
.pusaka::before {{ background: linear-gradient(0deg, rgba(15,42,82,.95) 18%, rgba(15,42,82,.15) 62%, transparent) !important; }}
.pusaka .cap span {{ color:#eef3fb !important; }} .pusaka .cap b {{ color:{EMAS_MUDA} !important; }}
[data-testid="stCaptionContainer"], .stCaption, [data-testid="stCaptionContainer"] p {{ color:{INK2} !important; }}
.stSlider [data-baseweb="slider"] div[role="slider"] {{ background:{BIRU} !important; border-color:{BIRU} !important; }}
div[data-baseweb="select"] > div {{ background: rgba(255,255,255,.85) !important; border-color: rgba(29,78,137,.2) !important; }}
</style>"""
