"""Draw the README's night scenes, in the colours and lettering of tirthpatel.codes.

GitHub blocks web fonts inside README images, so lettering is converted to outlines.

    pip install fonttools brotli uharfbuzz
    npm pack @fontsource/dm-serif-display @fontsource-variable/geist   # then unpack both
    python art/build.py dm-serif-display-latin-400-normal.woff2 geist-latin-wght-normal.woff2
"""
from __future__ import annotations

import io
import math
import random
import sys
from dataclasses import dataclass
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont

OUT = Path(__file__).parent
INK, SOFT, LILAC, WARM, GROUND, FRONT = "#ECEDF2", "#B4B6C6", "#B7A8FF", "#FFD596", "#0B0C12", "#07070C"
Point = tuple[float, float]

MOTION = """
.tw{animation:tw 5s ease-in-out infinite alternate}
.star{transform-box:fill-box;transform-origin:center;animation:spin 6s ease-in-out 2s infinite}
.meteor{opacity:0;animation:meteor 12s linear 3s infinite}
.edge{stroke-dasharray:1;animation:draw 2.4s ease-out .3s backwards}
.flame{transform-box:fill-box;transform-origin:50% 100%;animation:flame 1.1s ease-in-out infinite alternate}.flame.b{animation-duration:.8s;animation-delay:-.4s}
.glow{animation:tw 2.3s ease-in-out infinite alternate}
.spark{opacity:0;animation:spark 4s linear infinite}
@keyframes tw{to{opacity:.55}}
@keyframes spin{0%,72%,100%{transform:none}80%{transform:scale(.55) rotate(45deg)}88%{transform:scale(1.15) rotate(90deg)}}
@keyframes meteor{0%{opacity:0;transform:none}1%{opacity:1}7%,100%{opacity:0;transform:translate(-420px,223px)}}
@keyframes draw{from{stroke-dashoffset:1}}
@keyframes flame{from{transform:scale(1,.92) skewX(-3deg)}to{transform:scale(.94,1.08) skewX(3deg)}}
@keyframes spark{0%{opacity:0;transform:none}10%{opacity:1}100%{opacity:0;transform:translate(18px,-130px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


# --- lettering ---------------------------------------------------------------------------------

class Face:
    """A font that sets a line of text as one SVG path."""

    def __init__(self, path: str, weight: int | None = None) -> None:
        # HarfBuzz reads plain sfnt data, so unwrap the woff2 first.
        font = TTFont(path)
        font.flavor = None
        buffer = io.BytesIO()
        font.save(buffer)
        face = hb.Face(buffer.getvalue())
        self.font, self.upem = hb.Font(face), face.upem
        if weight:
            self.font.set_variations({"wght": weight})

    def text(self, text: str, x: float, y: float, size: float, fill: str, *, center: bool = False, tracking: float = 0, kern: bool = True) -> tuple[str, list[float]]:
        """The path, and the x of every glyph so that a star can sit on the i."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.font, buf, {"kern": kern, "liga": True})
        k, gap = size / self.upem, tracking * size
        if center:
            x -= (sum(p.x_advance * k + gap for p in buf.glyph_positions) - gap) / 2
        out: list[str] = []
        starts: list[float] = []
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            starts.append(x)
            ox, oy = x + pos.x_offset * k, y - pos.y_offset * k

            def put(op: str, *c: float) -> None:
                out.append(op + " ".join(f"{ox + c[i] * k:.1f} {oy - c[i + 1] * k:.1f}" for i in range(0, len(c), 2)))

            funcs = hb.DrawFuncs()
            funcs.set_move_to_func(lambda a, b, *_: put("M", a, b))
            funcs.set_line_to_func(lambda a, b, *_: put("L", a, b))
            funcs.set_quadratic_to_func(lambda a, b, c, d, *_: put("Q", a, b, c, d))
            funcs.set_cubic_to_func(lambda a, b, c, d, e, f, *_: put("C", a, b, c, d, e, f))
            funcs.set_close_path_func(lambda *_: out.append("Z"))
            self.font.draw_glyph(info.codepoint, funcs, None)
            x += pos.x_advance * k + gap
        return f'<path fill="{fill}" d="{"".join(out)}"/>', starts


# --- drawing helpers ---------------------------------------------------------------------------

def spark(x: float, y: float, r: float) -> str:
    """Four-point star."""
    q = r * 0.12
    return (f"M{x:.1f} {y - r:.1f}Q{x + q:.1f} {y - q:.1f} {x + r:.1f} {y:.1f}Q{x + q:.1f} {y + q:.1f} {x:.1f} {y + r:.1f}"
            f"Q{x - q:.1f} {y + q:.1f} {x - r:.1f} {y:.1f}Q{x - q:.1f} {y - q:.1f} {x:.1f} {y - r:.1f}Z")


def dots(points: list[Point], width: float, opacity: float, color: str = "#fff", css: str = "") -> str:
    d = "".join(f"M{x:.0f} {y:.0f}h.01" for x, y in points)
    return f'<g class="{css}"><path d="{d}" stroke="{color}" stroke-width="{width}" stroke-linecap="round" opacity="{opacity}"/></g>'


def stars(n: int, seed: int, w: float, h: float) -> str:
    r = random.Random(seed)
    scatter = lambda count: [(r.random() * w, r.random() * h) for _ in range(count)]
    return dots(scatter(n), 1.4, .4) + dots(scatter(n // 3), 2.1, .65, css="tw") + dots(scatter(n // 12), 3, .95)


def milky_way(a: Point, b: Point, spread: float, seed: int, n: int) -> str:
    """A soft band from a to b: two stretched glows, then thousands of faint stars in a few paths."""
    r, (ax, ay), (bx, by) = random.Random(seed), a, b
    length, angle = math.dist(a, b), math.degrees(math.atan2(by - ay, bx - ax))
    nx, ny = -(by - ay) / length, (bx - ax) / length
    glow = "".join(f'<ellipse cx="{(ax + bx) / 2:.0f}" cy="{(ay + by) / 2:.0f}" rx="{length * .62:.0f}" ry="{spread * k}" transform="rotate({angle:.1f} {(ax + bx) / 2:.0f} {(ay + by) / 2:.0f})" fill="url(#mw)" opacity="{o}"/>'
                   for k, o in ((2.3, .55), (1.1, .6)))

    def band(count: int, sigma: float) -> list[Point]:
        out = []
        for _ in range(count):
            t, off = r.random(), r.gauss(0, spread * sigma)
            out.append((ax + (bx - ax) * t + nx * off, ay + (by - ay) * t + ny * off))
        return out

    return glow + dots(band(n, .62), 1.2, .5, "#DAD5FF") + dots(band(n // 4, .5), 1.9, .7) + dots(band(n // 30, .6), 3, .9, WARM, "tw")


MILKY = '<radialGradient id="mw"><stop offset="0" stop-color="#8F7BE8" stop-opacity=".5"/><stop offset=".5" stop-color="#5B4CB0" stop-opacity=".22"/><stop offset="1" stop-color="#221F4C" stop-opacity="0"/></radialGradient>'


def trees(seed: int, ground: float, lo: float, hi: float, step: float, x0: float, x1: float) -> str:
    """A row of spruces, three tiers each, as path data."""
    r, d, x = random.Random(seed), "", x0
    while x < x1:
        h = lo + r.random() * (hi - lo)
        w = h * 0.2
        for top, bottom, k in ((1, 0.6, 0.55), (0.74, 0.28, 0.8), (0.46, 0, 1)):
            d += f"M{x - w * k:.0f} {ground - h * bottom:.0f}L{x:.0f} {ground - h * top:.0f}L{x + w * k:.0f} {ground - h * bottom:.0f}z"
        x += step * (0.6 + r.random() * 0.9)
    return d


def sky(low: str, mid: str = "#17152F") -> str:
    return f'<linearGradient id="k" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GROUND}"/><stop offset=".55" stop-color="{mid}"/><stop offset="1" stop-color="{low}"/></linearGradient>'


def frame(w: int, h: int, label: str, defs: str, body: str, rx: int = 16) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}"><style>{MOTION}</style>'
            f'<defs><clipPath id="r"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>{defs}</defs><g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="url(#k)"/>{body}</g></svg>\n')


# --- the observatory (top) ---------------------------------------------------------------------

def observatory(x: float, y: float, s: float) -> str:
    """A dome on a drum, its slit open and a telescope pointing up and to the left. x, y is the middle of its base."""
    return (f'<g transform="translate({x} {y}) scale({s})"><circle cx="-34" cy="-150" r="120" fill="url(#lamp)" class="glow"/>'
            f'<path d="M-92-96A92 92 0 0 1 92-96z" fill="#2B2958"/><path d="M-92-96A92 92 0 0 1-20-186Q-52-150-56-96z" fill="#45418A"/>'
            f'<path d="M-62-164Q-30-190-6-188-34-150-34-96H-66Q-70-134-62-164z" fill="{WARM}"/>'
            f'<path d="M-58-150Q-44-168-26-176-46-140-46-96H-60Q-64-126-58-150z" fill="#FFF0D2"/>'
            # telescope, through the slit
            f'<g transform="translate(-30 -122) rotate(50) scale(.92)"><path d="M-98-13H10V13H-98z" fill="#3B3870"/><path d="M-112-17h18v34h-18z" fill="#5A55A0"/><path d="M-98-13H10v6H-98z" fill="#6C66B8"/></g>'
            f'<path d="M-100-98H100V-86H-100z" fill="#5A55A0"/><path d="M-86-86H86V6H-86z" fill="#1C1A3C"/><path d="M-86-86H-52V6H-86z" fill="#2B2958"/>'
            f'<path d="M22-52q0-14 14-14t14 14V6H22z" fill="{WARM}"/><rect x="-32" y="-62" width="24" height="20" rx="3" fill="{WARM}" opacity=".85"/><path d="M-20-62v20" stroke="#1C1A3C" stroke-width="3"/></g>')


def person(x: float, y: float, s: float) -> str:
    """Someone looking up, with a lantern."""
    return (f'<g transform="translate({x} {y}) scale({s})"><circle cx="15" cy="-10" r="26" fill="url(#lamp)" class="glow"/><g fill="{FRONT}"><path d="M-7 0-5-20Q-9-40 0-42 9-40 6-20L8 0H2L0-16-2 0z"/><circle cx="-1" cy="-49" r="6.500"/>'
            f'<path d="M4-36 15-20" stroke="{FRONT}" stroke-width="4"/></g><rect x="12" y="-19" width="7" height="10" rx="2" fill="{WARM}"/></g>')


LAMP = f'<radialGradient id="lamp"><stop offset="0" stop-color="{WARM}" stop-opacity=".5"/><stop offset="1" stop-color="{WARM}" stop-opacity="0"/></radialGradient>'


def night(serif: Face, sans: Face, *, phone: bool) -> str:
    w, h = (720, 940) if phone else (1280, 580)
    left, base, size, small = (48, 176, 134, 37) if phone else (72, 214, 146, 32)
    ox, oy, scale = (500, 780, 1.12) if phone else (1010, 436, 1.12)
    defs = (sky("#3A3580", "#1A1838") + MILKY + LAMP +
            '<linearGradient id="t" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    band = milky_way((120, 800), (760, 330), 62, 5, 900) if phone else milky_way((560, 560), (1240, -60), 66, 5, 1200)
    mx, my = (600, 330) if phone else (900, 40)
    body = stars(170, 21, w, h * .8) + band + f'<g class="meteor"><path transform="translate({mx} {my}) rotate(-28)" d="M0 0h130v2H0z" fill="url(#t)"/></g>'
    # far ridge, then the hill the observatory stands on
    body += (f'<path d="M-20 {h - 100}Q{w * .2:.0f} {h - 190} {w * .42:.0f} {h - 120}T{w * .8:.0f} {h - 150}T{w + 20} {h - 130}V{h}H-20z" fill="#2C2A60"/>'
             f'<path d="{trees(3, h - 74, 26, 58, 17, -10, w + 20)}M-10 {h - 80}H{w + 10}V{h}H-10z" fill="#1D1B42"/>'
             f'{observatory(ox, oy, scale)}'
             f'<path d="M-20 {h - 34}C{w * .3:.0f} {h - 50} {ox - 330} {h - 30} {ox - 170} {oy + 6}Q{ox - 120} {oy - 6} {ox} {oy - 2}T{ox + 170} {oy + 8}Q{ox + 260} {oy + 40} {w + 40} {oy + 60}V{h + 10}H-20z" fill="{FRONT}"/>'
             f'<path d="{trees(12, h - 10, 60, 130, 38, -20, ox - 300)}{trees(16, oy + 74, 70, 140, 36, ox + 165, w + 30)}" fill="{FRONT}"/>{person(ox - 158, oy + 8, 1.05)}')
    name, starts = serif.text("T\u0131rth Patel", left, base, size, INK, tracking=-0.015, kern=False)
    body += name + f'<path class="star" fill="{WARM}" d="{spark(starts[1] + size * .145, base - size * .64, size * .115)}"/>'
    y = base + size * .54
    pitch = ["I build AI software you can", "test, trace and trust."] if phone else ["I build AI software you can test, trace and trust."]
    for i, (line, fill) in enumerate([("Software and AI developer.", LILAC), *((t, INK) for t in pitch)]):
        body += sans.text(line, left, y + i * small * 1.42, small, fill)[0]
    return frame(w, h, "Tirth Patel. Software and AI developer. I build AI software you can test, trace and trust.", defs, body)


# --- the projects ------------------------------------------------------------------------------

@dataclass(frozen=True)
class Figure:
    """A constellation on a 200 x 200 field. The first two stars are drawn as sparks."""
    label: str
    low: str   # the sky at the horizon
    mid: str
    stars: list[Point]
    strokes: list[list[int]]


def ring(cx: float, cy: float, r: float, n: int) -> list[Point]:
    return [(cx + r * math.cos(math.tau * i / n - .3), cy + r * math.sin(math.tau * i / n - .3)) for i in range(n)]


FIGURES = {
    "substrate": Figure("A gate drawn in stars above a mountain pass", "#4A3FA0", "#201C48",
                        [(100, 26), (150, 112), (50, 58), (150, 58), (50, 164), (150, 164), (50, 112), (74, 78)], [[4, 6, 2, 0, 3, 1, 5], [2, 3], [1, 7]]),
    "forest": Figure("A spruce drawn in stars above a forest", "#1F6B66", "#10312F",
                     [(100, 20), (100, 174), (70, 74), (130, 74), (84, 74), (116, 74), (48, 136), (152, 136), (100, 136)], [[0, 2, 4, 6, 8, 7, 5, 3, 0], [8, 1]]),
    "contextbridge": Figure("A bridge drawn in stars above two shores of a lake", "#2F5FA8", "#142A54",
                            [(58, 42), (142, 42), (4, 122), (196, 122), (58, 122), (142, 122), (100, 98), (100, 122), (58, 156), (142, 156)],
                            [[2, 4, 7, 5, 3], [2, 0, 6, 1, 3], [0, 4, 8], [1, 5, 9], [6, 7]]),
    "instax": Figure("A camera drawn in stars above a camera on a tripod", "#8C3F70", "#3B1C3E",
                     [(150, 84), (78, 42), (32, 66), (168, 66), (168, 152), (32, 152), (66, 66), (118, 42), (130, 66), *ring(98, 110, 27, 6)],
                     [[2, 6, 1, 7, 8, 3, 4, 5, 2], [9, 10, 11, 12, 13, 14, 9]]),
}
W, H = 760, 640


def ground(name: str) -> str:
    """What stands under each constellation."""
    if name == "substrate":
        return (f'<path d="M-10 430 90 340 150 384 250 300 330 392 430 392 520 306 600 372 680 330 770 420V490H-10z" fill="#2A2560"/><path d="M250 300 222 324 246 330 262 322 282 338zM520 306 492 330 518 334 534 326 552 334z" fill="#8E84D8"/>'
                f'<path d="M340 490Q400 440 378 404 372 392 380 388 400 410 388 436 396 460 430 490z" fill="{WARM}" opacity=".45"/><path d="M-10 452Q170 400 350 470L340 490H-10zM770 446Q600 404 410 466L430 490H770z" fill="{FRONT}"/><path d="{trees(4, 474, 40, 88, 30, -10, 270)}{trees(6, 474, 40, 88, 30, 510, 780)}" fill="{FRONT}"/>')
    if name == "forest":
        return f'<path d="{trees(8, 440, 60, 110, 20, -10, 780)}M0 430H760V490H0z" fill="#124440"/><path d="{trees(9, 490, 80, 170, 34, -10, 300)}{trees(11, 490, 80, 170, 34, 470, 790)}{trees(13, 490, 50, 84, 26, 290, 480)}M0 474H760V490H0z" fill="{FRONT}"/>'
    if name == "contextbridge":
        r = random.Random(2)
        ripples = "".join(f"M{170 + r.random() * 380:.0f} {416 + r.random() * 56:.0f}h{24 + r.random() * 60:.0f}" for _ in range(16))
        lights = "".join(f'<rect x="{x}" y="{y}" width="8" height="9" fill="{WARM}"/><path d="M{x + 4} 414v26" stroke="{WARM}" stroke-width="4" stroke-dasharray="5 5" opacity=".5"/>' for x, y in ((206, 390), (226, 382), (540, 388), (562, 380)))
        return (f'<rect y="404" width="760" height="90" fill="#1B3A78"/><path d="{ripples}" stroke="#A9C8F5" stroke-width="2" opacity=".4"/>'
                f'<path d="M-10 404V372Q90 340 180 372T264 404zM770 404V368Q670 340 580 370T504 404z" fill="#0C1836"/><path d="M196 404v-20l14-12 14 12v-10l10-9 10 9v30zM530 404v-20l14-12 12 12v-12l14-12 14 12v32z" fill="#0C1836"/>{lights}'
                f'<path d="{trees(5, 404, 30, 64, 20, -10, 180)}{trees(7, 404, 30, 64, 20, 600, 780)}" fill="#0C1836"/>')
    return (f'<path d="M-10 410Q200 350 400 400T770 380V490H-10z" fill="#4A2350"/><path d="M-10 462Q180 410 380 440T770 430V490H-10z" fill="{FRONT}"/><path d="{trees(6, 470, 50, 110, 30, -10, 190)}{trees(9, 470, 50, 120, 30, 600, 780)}" fill="{FRONT}"/>'
            f'<g fill="{FRONT}"><path d="M376 386 346 448M384 386 414 448M380 386V448" stroke="{FRONT}" stroke-width="5"/><g transform="rotate(-24 380 372)"><rect x="356" y="356" width="46" height="32" rx="5"/><path d="M400 362h20v20h-20z"/></g><circle cx="364" cy="366" r="3.500" fill="#FF8B7C"/></g>{person(318, 446, 1.15)}')


def project(name: str, fig: Figure) -> str:
    s, ox, oy = 1.9, 190, 50
    at = [(ox + x * s, oy + y * s) for x, y in fig.stars]
    edges = "".join('<path class="edge" pathLength="1" fill="none" stroke="' + LILAC + '" stroke-width="2.400" stroke-linejoin="round" stroke-linecap="round" d="M' + "L".join(f"{at[i][0]:.0f} {at[i][1]:.0f}" for i in line) + '"/>' for line in fig.strokes)
    nodes = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="5" fill="#fff"/>' for x, y in at[2:]) + "".join(f'<path class="star" d="{spark(x, y, 17)}" fill="{WARM}"/>' for x, y in at[:2])
    return frame(W, H, fig.label, sky(fig.low, fig.mid), stars(150, len(name), W, 540) + edges + nodes + f'<g transform="translate(0 160)">{ground(name)}</g>', 22)


# --- the campfire (contact) --------------------------------------------------------------------

def chair(x: float, y: float, flip: int) -> str:
    return (f'<g transform="translate({x} {y}) scale({flip * 1.25} 1.25)"><path d="M-26-74-12-26H34L30-16H-18L-38-72z" fill="#4A4390"/><path d="M-32-70-14-22M-14-20 28 6M30-20-16 6M-22-42H22V-22" fill="none" stroke="#191733" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>')


def camp(serif: Face, *, phone: bool) -> str:
    w, h = (720, 780) if phone else (1280, 520)
    cx, gy, size = w / 2, h - 76, 74 if phone else 66
    lines = ["Hiring a software", "or AI engineer?", "Let\u2019s talk."] if phone else ["Hiring a software or AI engineer?", "Let\u2019s talk."]
    defs = (sky("#3A3580", "#1A1838") + MILKY + '<radialGradient id="fire"><stop offset="0" stop-color="#FFB45E" stop-opacity=".62"/><stop offset=".5" stop-color="#FF8A4C" stop-opacity=".2"/><stop offset="1" stop-color="#FF8A4C" stop-opacity="0"/></radialGradient>')
    body = stars(170, 9, w, h * .75)
    body += (f'<path d="{trees(3, gy - 6, 60, 120, 26, -10, w + 20)}M0 {gy - 14}H{w}V{h}H0z" fill="#1D1B42"/><path d="{trees(12, gy + 40, 150, 270, 50, -30, cx - (270 if phone else 400))}{trees(17, gy + 40, 150, 270, 50, cx + (290 if phone else 420), w + 40)}M-10 {gy + 4}Q{cx} {gy - 18} {w + 10} {gy + 4}V{h}H-10z" fill="{FRONT}"/>'
             f'<ellipse cx="{cx}" cy="{gy - 24}" rx="330" ry="190" fill="url(#fire)" class="glow"/><ellipse cx="{cx}" cy="{gy + 18}" rx="250" ry="24" fill="#FF9A52" opacity=".22"/>')
    # a small tent, lit from inside, behind the fire on wide screens
    if not phone:
        body += f'<g transform="translate({cx + 330} {gy + 6})"><path d="M-84 0 0-104 84 0z" fill="#4A4390"/><path d="M-34 0 0-104 34 0z" fill="{WARM}" opacity=".85"/><path d="M0-104V0" stroke="#4A4390" stroke-width="4"/><path d="M-84 0 0-104 8-116M0-104-8-116" stroke="#2B2958" stroke-width="5" fill="none"/></g>'
    body += chair(cx - 150, gy + 14, 1) + chair(cx + 150, gy + 14, -1)
    body += (f'<g transform="translate({cx} {gy + 14}) scale(1.2)"><path class="flame" d="M0-92C10-62 34-52 32-22 31-4 16 2 0 2S-31-4-32-22C-33-42-16-46-14-62-6-58-2-72 0-92z" fill="#FF8A4C"/><path class="flame b" d="M2-58C8-40 20-34 19-16 18-4 10 0 0 0S-18-4-19-16C-19-30-8-32-6-42-1-40 1-48 2-58z" fill="{WARM}"/>'
             f'<path d="M-44 8 40-8M44 8-40-8" stroke="#3A2436" stroke-width="13" stroke-linecap="round"/>'
             + "".join(f'<circle class="spark" style="animation-delay:{-i * .8:.1f}s" cx="{x}" cy="-80" r="2.400" fill="{WARM}"/>' for i, x in enumerate((-14, 8, -4, 18, 0))) + "</g>")
    for i, line in enumerate(lines):
        body += serif.text(line, cx, (112 if phone else 108) + i * size * 1.14, size, "#fff", center=True, tracking=-.01)[0]
    return frame(w, h, "Hiring a software or AI engineer? Let\u2019s talk. Two chairs by a campfire, both free.", defs, body)


def main() -> None:
    serif, sans = Face(sys.argv[1]), Face(sys.argv[2], weight=420)
    files = {name: project(name, fig) for name, fig in FIGURES.items()}
    for size, phone in (("wide", False), ("phone", True)):
        files |= {f"observatory-{size}": night(serif, sans, phone=phone), f"campfire-{size}": camp(serif, phone=phone)}
    for name, text in files.items():
        (OUT / f"{name}.svg").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
