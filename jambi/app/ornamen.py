"""Ornamen bernuansa Jambi, digambar sendiri sebagai SVG (bukan lambang resmi pemerintah daerah).

Angso Duo: sepasang angsa dalam legenda berdirinya Tanah Pilih (Kota Jambi) dan motif batik Jambi.
Duren pecah: motif batik Jambi, disederhanakan menjadi pola latar.
"""
from __future__ import annotations

from urllib.parse import quote

EMAS, EMAS_MUDA = "#c8962e", "#f0cd84"


def uri(svg: str) -> str:
    return "data:image/svg+xml," + quote(svg)


def angsa(x: float, y: float, s: float = 1, balik: bool = False, warna: str = EMAS_MUDA, kelas: str = "") -> str:
    """Seekor angsa berenang; (x, y) = titik garis air di tengah badan."""
    return (f"<g class='{kelas}'><g transform='translate({x} {y}) scale({-s if balik else s} {s})' fill='{warna}'>"
            "<path d='M-46 -6 C-52 -20 -44 -30 -34 -31 C-20 -33 -8 -28 4 -24 C14 -21 20 -26 19 -36 C18 -46 10 -54 12 -66 "
            "C14 -78 26 -83 35 -77 C40 -74 42 -70 41 -66 L50 -61 C46 -58 41 -58 37 -60 C32 -67 25 -66 25 -58 "
            "C25 -48 36 -42 36 -25 C36 -8 20 0 0 0 C-22 0 -40 0 -46 -6Z'/>"
            "<path d='M-34 -22 C-20 -26 -4 -20 10 -14 M-30 -15 C-18 -18 -4 -13 6 -8' fill='none' stroke='#7a1f2e' "
            "stroke-opacity='.55' stroke-width='2.2' stroke-linecap='round'/>"
            "<circle cx='33' cy='-71' r='1.8' fill='#4a0f1b'/></g></g>")


LOGO = (f"<svg viewBox='0 0 120 84' xmlns='http://www.w3.org/2000/svg'>{angsa(33, 66, .62)}{angsa(87, 66, .62, True)}"
        f"<path d='M8 72 Q20 67 32 72 T56 72 T80 72 T104 72 T116 72' fill='none' stroke='{EMAS}' stroke-width='3' stroke-linecap='round'/>"
        f"<path d='M24 80 Q36 75 48 80 T72 80 T96 80' fill='none' stroke='{EMAS}' stroke-width='2.4' stroke-linecap='round' opacity='.7'/></svg>")

MOTIF = uri("<svg xmlns='http://www.w3.org/2000/svg' width='72' height='72' viewBox='0 0 72 72'>"
            "<g fill='none' stroke='#ffffff' stroke-opacity='0.07' stroke-width='1.2'>"
            + "".join(f"<path transform='rotate({a} 36 36)' d='M36 33 C27 26 27 13 36 5 C45 13 45 26 36 33 M36 28 V13'/>"
                      for a in (0, 90, 180, 270))
            + "<path d='M0 0 L9 9 M72 0 L63 9 M0 72 L9 63 M72 72 L63 63'/><circle cx='36' cy='36' r='2.4'/></g></svg>")


def _riak(y: float, warna: str, op: float, lebar: int = 1200, amp: float = 4, pjg: int = 60) -> str:
    d = f"M-120 {y} Q{-120 + pjg / 2} {y - amp} {-120 + pjg} {y}" + "".join(
        f" T{x} {y}" for x in range(-120 + 2 * pjg, lebar + 240, pjg))
    return f"<path d='{d}' fill='none' stroke='{warna}' stroke-opacity='{op}' stroke-width='1.6'/>"


def _candi(x: float, y: float, s: float, warna: tuple[str, str, str]) -> str:
    """Candi bata bertingkat (terinspirasi kompleks Muaro Jambi); (x, y) = tengah alas."""
    muka, gelap, terang = warna
    g = [f"<g transform='translate({x} {y}) scale({s})'>"]
    for lebar, y0, t in ((200, -22, 22), (176, -40, 18), (140, -66, 26), (120, -80, 14), (88, -108, 28), (70, -118, 10)):
        g.append(f"<rect x='{-lebar / 2}' y='{y0}' width='{lebar}' height='{t}' fill='{muka}'/>"
                 f"<rect x='{-lebar / 2}' y='{y0}' width='{lebar}' height='3' fill='{terang}'/>")
        g += [f"<path d='M{-lebar / 2} {yy} H{lebar / 2}' stroke='{gelap}' stroke-opacity='.45' stroke-width='1'/>"
              for yy in range(int(y0) + 8, int(y0 + t), 6)]
    g.append(f"<path d='M-20 0 L-13 -80 H13 L20 0Z' fill='{gelap}'/>")
    g += [f"<path d='M{-20 + i * .7:.1f} {-i * 8} H{20 - i * .7:.1f}' stroke='{terang}' stroke-opacity='.75' stroke-width='1.6'/>"
          for i in range(1, 10)]
    g.append(f"<path d='M-9 -80 V-98 Q0 -108 9 -98 V-80Z' fill='#2b0a10'/></g>")
    return "".join(g)


def _gentala(x: float, y: float, s: float, muka: str, garis: str) -> str:
    """Menara jam berkubah dan jembatan pejalan kaki (terinspirasi Gentala Arasy); (x, y) = kaki menara."""
    kabel = "".join(f"<path d='M-150 -92 L{-150 + d} -22 M-150 -92 L{-150 - d} -22 M-320 -92 L{-320 + d} -22 M-320 -92 L{-320 - d} -22'/>"
                    for d in (20, 40, 60, 80))
    return (f"<g transform='translate({x} {y}) scale({s})'>"
            f"<g fill='none' stroke='{garis}' stroke-width='1.3' stroke-opacity='.85'>{kabel}</g>"
            f"<path d='M-430 -14 Q-235 -34 -34 -14' fill='none' stroke='{garis}' stroke-width='6'/>"
            f"<path d='M-157 6 L-152 -100 H-148 L-143 6Z M-327 6 L-322 -100 H-318 L-313 6Z' fill='{muka}'/>"
            f"<path d='M-34 0 V-34 H34 V0Z' fill='{muka}'/><path d='M-19 -34 L-15 -120 H15 L19 -34Z' fill='{muka}'/>"
            f"<rect x='-21' y='-130' width='42' height='12' fill='{garis}'/><rect x='-15' y='-152' width='30' height='22' fill='{muka}'/>"
            f"<circle cx='0' cy='-141' r='8' fill='#fff8e6'/><path d='M0 -141 V-147 M0 -141 H4' stroke='#4a0f1b' stroke-width='1.5'/>"
            f"<path d='M-17 -152 C-19 -170 -6 -174 0 -186 C6 -174 19 -170 17 -152Z' fill='{garis}'/>"
            f"<path d='M0 -186 V-198' stroke='{garis}' stroke-width='2'/>"
            f"<path d='M-26 0 V-18 Q-20 -26 -14 -18 V0 M-6 0 V-18 Q0 -26 6 -18 V0 M14 0 V-18 Q20 -26 26 -18 V0' fill='#2b0a10' fill-opacity='.55'/></g>")


HERO = f"""<svg viewBox='0 0 1200 230' preserveAspectRatio='xMaxYMax slice' xmlns='http://www.w3.org/2000/svg' aria-hidden='true'>
<defs><linearGradient id='langit' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#4a0f1b'/><stop offset='.55' stop-color='#8a2636'/>
<stop offset='1' stop-color='#d98a3d'/></linearGradient><linearGradient id='air' x1='0' y1='0' x2='0' y2='1'>
<stop offset='0' stop-color='#a5483a'/><stop offset='1' stop-color='#4a0f1b'/></linearGradient></defs>
<rect width='1200' height='230' fill='url(#langit)'/><circle cx='960' cy='112' r='44' fill='#f8dc9a' opacity='.92'/>
<circle cx='960' cy='112' r='66' fill='#f8dc9a' opacity='.16'/>
<path d='M420 176 L600 92 Q628 78 652 94 L800 160 L900 140 L1200 168 V190 H420Z' fill='#5e1622' opacity='.75'/>
<path d='M380 178 Q600 156 820 172 T1200 164 V192 H380Z' fill='#430d18' opacity='.85'/>
<rect y='178' width='1200' height='52' fill='url(#air)'/>
{_candi(822, 180, .5, ('#7c2a26', '#4c1318', '#d98a5a'))}{_gentala(1150, 180, .66, '#5a1420', '#f0cd84')}
{_riak(194, '#f8dc9a', .5)}{_riak(207, '#f8dc9a', .32)}{_riak(219, '#f8dc9a', .2)}
{angsa(690, 210, .34)}{angsa(740, 212, .34, True)}</svg>"""

KARTU_BUDAYA = {
    "Candi Muaro Jambi": ("Kompleks percandian bata di tepi Batanghari, jejak pusat belajar Buddha masa Melayu–Sriwijaya.",
        f"<rect width='320' height='190' fill='#f3cf9a'/><circle cx='250' cy='52' r='24' fill='#fff3d6'/>"
        f"<path d='M0 130 Q60 96 120 122 T240 112 T320 126 V190 H0Z' fill='#0f6f63'/><rect y='148' width='320' height='42' fill='#1d8a72'/>"
        f"{_candi(160, 158, 1.02, ('#b4533a', '#7d2f25', '#e9a27c'))}"),
    "Gentala Arasy": ("Jembatan pejalan kaki dan menara jam di atas Sungai Batanghari, ikon Kota Jambi.",
        f"<rect width='320' height='190' fill='#5c1623'/><circle cx='92' cy='56' r='26' fill='#f0cd84'/>"
        f"<rect y='142' width='320' height='48' fill='#3a0a14'/>{_gentala(262, 148, .66, '#a23a45', '#f0cd84')}"
        f"{_riak(158, '#f0cd84', .55, 320)}{_riak(172, '#f0cd84', .3, 320)}"),
    "Gunung Kerinci": ("Gunung api tertinggi di Indonesia (3.805 m) dengan hamparan kebun teh Kayu Aro di kakinya.",
        "<rect width='320' height='190' fill='#cfe6e0'/><path d='M168 34 q-12 -14 4 -20 q18 -6 8 -14' fill='none' stroke='#fff' stroke-width='9' stroke-linecap='round'/>"
        "<path d='M0 150 L128 52 Q160 28 190 50 L320 142 V190 H0Z' fill='#2c6e69'/><path d='M128 52 Q160 28 190 50 L204 62 L186 74 L172 60 L156 78 L142 62 L118 60Z' fill='#7d4a3c'/>"
        "<path d='M0 146 Q80 122 160 142 T320 134 V190 H0Z' fill='#0f8f7e'/><g fill='none' stroke='#0a6257' stroke-width='3'>"
        + "".join(f"<path d='M0 {152 + i * 9} Q80 {130 + i * 9} 160 {149 + i * 8} T320 {142 + i * 9}'/>" for i in range(5)) + "</g>"),
    "Batik Angso Duo": ("Motif sepasang angsa penunjuk Tanah Pilih, legenda berdirinya Kota Jambi.",
        "<rect width='320' height='190' fill='#7a1f2e'/><g fill='none' stroke='#f0cd84' stroke-opacity='.4' stroke-width='1.6'>"
        + "".join(f"<g transform='translate({x} {y})'>" + "".join(
            f"<path transform='rotate({a})' d='M0 -3 C-7 -9 -7 -18 0 -24 C7 -18 7 -9 0 -3'/>" for a in (0, 90, 180, 270)) + "</g>"
            for x in range(20, 330, 56) for y in (20, 170)) + "</g>"
        + angsa(112, 128, .95) + angsa(208, 128, .95, True)
        + "<path d='M40 138 Q55 130 70 138 T100 138 T130 138 T160 138 T190 138 T220 138 T250 138 T280 138' fill='none' stroke='#c8962e' stroke-width='3.4' stroke-linecap='round'/>"),
}


def kartu_budaya(judul: str) -> str:
    teks, isi = KARTU_BUDAYA[judul]
    svg = (f"<svg viewBox='0 0 320 190' preserveAspectRatio='xMidYMid slice' role='img' aria-label='Ilustrasi {judul}' "
           f"xmlns='http://www.w3.org/2000/svg'>{isi}</svg>")
    return f"<div class='budaya'>{svg}<div class='cap'><b>{judul}</b><span>{teks}</span></div></div>"


AVATAR = ("<svg viewBox='0 0 60 60'><circle cx='30' cy='24' r='11' fill='#e9b98f'/><path d='M17 19 Q19 8 30 5 L36 2 L38 9 Q43 12 43 19 Q30 14 17 19Z' "
          "fill='#7a1f2e'/><path d='M17 19 Q30 14 43 19' stroke='#c8962e' stroke-width='2.2' fill='none'/><path d='M8 60 C10 42 50 42 52 60Z' "
          "fill='#0f8f7e'/><path d='M25 43 L30 52 L35 43' fill='#fff'/></svg>")

INTRO = f"""<style>
section[data-testid="stSidebar"], header[data-testid="stHeader"] {{ animation: jb-sb .8s ease-out 4.6s both; }}
@keyframes jb-sb {{ from {{ opacity:0; visibility:hidden; }} to {{ opacity:1; visibility:visible; }} }}
.sambut {{ position:fixed; inset:0; z-index:2147483000; display:flex; align-items:center; justify-content:center; text-align:center;
  overflow:hidden; background:linear-gradient(180deg,#33080f 0%,#7a1f2e 52%,#c56a36 74%,#4a0f1b 74.2%,#33080f 100%);
  animation:jb-keluar .8s ease-in 4.4s forwards; }}
.sambut::before {{ content:""; position:absolute; inset:0; background-image:url("{MOTIF}"); }}
.sambut .surya {{ position:absolute; left:50%; top:74%; width:46vmin; height:46vmin; margin:-23vmin 0 0 -23vmin; border-radius:50%;
  background:#f8dc9a; opacity:.9; clip-path:inset(0 0 50% 0); animation:jb-terbit 2.2s cubic-bezier(.2,.8,.2,1) both; }}
.sambut svg.sungai {{ position:absolute; left:0; right:0; bottom:0; width:100%; height:46%; }}
.sambut .riak {{ animation:jb-riak 3s linear infinite; }}
.sambut .kiri {{ animation:jb-kiri 2.6s cubic-bezier(.2,.7,.2,1) both; }} .sambut .kanan {{ animation:jb-kanan 2.6s cubic-bezier(.2,.7,.2,1) both; }}
.sambut .isi {{ position:relative; margin-top:-34vh; padding:0 20px; }}
.sambut .h {{ font-family:'Marcellus',Georgia,serif; font-size:clamp(34px,6vw,70px); color:#fff3d6; line-height:1.05;
  animation:jb-naik 1s ease-out 1.1s both; }}
.sambut .s {{ font-size:clamp(14px,1.7vw,20px); color:#f6dcc0; margin-top:12px; animation:jb-naik 1s ease-out 1.6s both; }}
.sambut .s b {{ color:#f0cd84; }}
@keyframes jb-terbit {{ from {{ transform:translateY(24vmin); }} to {{ transform:none; }} }}
@keyframes jb-riak {{ to {{ transform:translateX(-120px); }} }}
@keyframes jb-kiri {{ from {{ transform:translateX(-520px); }} to {{ transform:none; }} }}
@keyframes jb-kanan {{ from {{ transform:translateX(520px); }} to {{ transform:none; }} }}
@keyframes jb-naik {{ from {{ opacity:0; transform:translateY(16px); }} to {{ opacity:1; transform:none; }} }}
@keyframes jb-keluar {{ to {{ opacity:0; visibility:hidden; }} }}
@media (prefers-reduced-motion: reduce) {{ .sambut {{ display:none; }} section[data-testid="stSidebar"], header[data-testid="stHeader"] {{ animation:none; }} }}
</style><div class='sambut'><div class='surya'></div>
<svg class='sungai' viewBox='0 0 1200 300' preserveAspectRatio='xMidYMid slice'><g class='riak'>{_riak(150, '#f0cd84', .6, 1400, 6)}{_riak(185, '#f0cd84', .4, 1400, 6)}
{_riak(225, '#f0cd84', .25, 1400, 6)}{_riak(265, '#f0cd84', .15, 1400, 6)}</g>{angsa(545, 172, 1.05, False, EMAS_MUDA, 'kiri')}{angsa(655, 172, 1.05, True, EMAS_MUDA, 'kanan')}</svg>
<div class='isi'><div class='h'>Selamat Datang</div><div class='s'>di Bumi <b>Sepucuk Jambi Sembilan Lurah</b></div></div></div>"""
