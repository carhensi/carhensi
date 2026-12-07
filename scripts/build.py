#!/usr/bin/env python3
"""Render the SVG assets of the carhensi profile README.

Writes assets/<name>-light.svg and assets/<name>-dark.svg. Repo facts
(language, licence, stars) come from the public GitHub API via `gh`.

Usage: python3 -I scripts/build.py
"""
import html
import json
import random
import subprocess
from pathlib import Path

USER = "carhensi"
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
HOMEPAGE = ROOT / "out" / "homepage"   # calm variant without the easter eggs, not committed
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"

THEMES = {
    "light": dict(card="#f6f8fa", border="#d1d9e0", text="#1f2328", muted="#59636e", chip="#eef1f4",
                  accent="#2f7d5b"),
    "dark": dict(card="#151b23", border="#30363d", text="#f0f6fc", muted="#9198a1", chip="#212830",
                 accent="#5cc28f"),
}
LANG_COLORS = {"Rust": "#dea584", "TeX": "#3D6117", "TypeScript": "#3178c6", "Python": "#3572A5"}

PROJECTS = [
    dict(repo="carhensi/telenot-esp-bridge", title="Telenot ESP Bridge",
         lines=["Telenot complex 400 / hiplex 8400H alarm panel",
                "to HomeKit and Home Assistant, on an ESP32."],
         extra=["ESP32"]),
    dict(repo="carhensi/kbv-it-sicherheit-template", title="KBV IT-Sicherheit",
         lines=["Audit-ready IT security documentation for",
                "medical practices (KBV, § 390 SGB V)."],
         extra=["LaTeX"]),
]


def gh(*args):
    out = subprocess.run(["gh", *args], check=True, capture_output=True, text=True)
    return json.loads(out.stdout)


def esc(s):
    return html.escape(str(s), quote=True)


def svg_open(w, h, label, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{esc(label)}"><style>text{{font-family:{FONT}}}{style}{REDUCED}</style>')


# ------------------------------------------------------------------ header
#
# Melle from the south-west, after the well-known view over the town:
# St. Petri on the left (sandstone tower, tall slate spire, red-tiled nave),
# St. Matthäus on the right (green copper helm with lantern and clock),
# red roofs and half-timbered gables in between, a sea of trees in front
# and the hazy Wiehengebirge with the Diedrichsburg behind.

W, H = 880, 210

COL = {
    "light": dict(sky1="#5b6aa8", sky2="#ffc99a", sun="#fff4d6", glow="#ffe7b0", cloud="#f6c3b0",
                  far="#8f8fb4", far2="#77789f", mid="#6f7f86", stone="#d9b98c", stone2="#b59872",
                  slate="#343c55", copper="#3f7f72", roof="#9c4a3e", roof2="#843f37", roofd="#454a63",
                  wall="#d8cbbd", wall2="#c8b9ab", timber="#5a3f37", window="#ffcf6b", winop="1",
                  tree=("#3e5d45", "#4b6b4c", "#36513f", "#587852", "#a26c3c", "#8f5236"),
                  hi=("#5c7f58", "#6a8d5f", "#517250", "#7a9a64", "#d2934f", "#be7346"), trunk="#3a2f2a",
                  horizon="#ff9a6a", nstars=16,
                  smoke="#efe6ee", star="#fffaf0", text="#1f2328", muted="#59636e", fade="#ffffff"),
    "dark": dict(sky1="#070c19", sky2="#1c2546", sun="#f3ecc8", glow="#7d7650", cloud="#2a3554",
                 far="#1b2438", far2="#18202f", mid="#141c27", stone="#3a3a44", stone2="#2e2f38",
                 slate="#141922", copper="#24483f", roof="#3b2a2c", roof2="#312326", roofd="#1c2029",
                 wall="#262833", wall2="#20222c", timber="#16181f", window="#f2c86b", winop="1",
                 tree=("#0f1a16", "#13211b", "#0c1612", "#172820", "#1f1d17", "#221a15"),
                  hi=("#1b2c26", "#1f322a", "#18281f", "#233a2e", "#2e2a20", "#30261d"), trunk="#0b0f0c",
                 horizon="#2a3560", nstars=45,
                 smoke="#7a8499", star="#cfd8e8", text="#f0f6fc", muted="#9198a1", fade="#0d1117"),
}


def win(c, theme, x, y, w=2.6, h=3.2, rnd=None, arched=False):
    """A window: grey in daylight, warm and gently flickering at night."""
    if rnd and rnd.random() < .35:
        return ""
    delay = f' style="animation-delay:-{rnd.uniform(0, 9):.1f}s"' if rnd else ""
    return (f'<rect class="win" x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" rx="{w / 2 if arched else .4}" '
            f'fill="{c["window"]}" filter="url(#lit)"{delay}/>')


def hills(c, theme):
    rnd = random.Random(11)
    # Wiehengebirge: long, even, wooded ridge in the haze
    pts, x = [], 300.0
    while x <= W + 20:
        pts.append((x, 104 - 10 * (1 - abs(x - 600) / 340) + rnd.uniform(-1.5, 1.5)))
        x += 16
    d = "M300 210 " + " ".join(f"L{x:.0f} {y:.1f}" for x, y in pts) + f" L{W} 210 Z"
    o = [f'<path d="{d}" fill="{c["far"]}"/>']

    def ridge_y(px):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            if x1 <= px <= x2:
                return y1 + (y2 - y1) * (px - x1) / (x2 - x1)
        return pts[-1][1]

    # Diedrichsburg: round keep with battlements, small house beside it
    bx, by = 600, ridge_y(600) + 1
    f = c["far2"]
    o.append(f'<rect x="{bx - 3.5}" y="{by - 17}" width="7" height="17" fill="{f}"/>'
             + "".join(f'<rect x="{bx - 4.5 + i * 2.4:.1f}" y="{by - 19.5}" width="1.6" height="2.5" fill="{f}"/>' for i in range(4))
             + f'<rect x="{bx - 4.5}" y="{by - 17.5}" width="9" height="1.6" fill="{f}"/>'
             f'<path d="M{bx + 3} {by - 7} l4 -4 l4 4 V{by} H{bx + 3} Z" fill="{f}"/>')
    # nearer, rounder hills (Meller Berge)
    d, x, y = "M300 210 L300 132", 300, 132
    while x < W:
        nx = min(W, x + rnd.uniform(70, 130))
        ny = 128 + rnd.uniform(-5, 7)
        d += f" Q{(x + nx) / 2:.0f} {min(y, ny) - 12:.0f} {nx:.0f} {ny:.0f}"
        x, y = nx, ny
    o.append(f'<path d="{d} L{W} 210 Z" fill="{c["mid"]}"/>')
    return "".join(o)


def house(c, theme, rnd, x, base, w, h, fachwerk=False, roof=None):
    roof = roof or (c["roof"] if rnd.random() < .7 else c["roof2"])
    wall = c["wall"] if rnd.random() < .6 else c["wall2"]
    top = base - h
    peak = top - w * .62
    o = [f'<rect x="{x:.1f}" y="{top:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{wall}"/>',
         f'<path d="M{x - 1.5:.1f} {top + .5:.1f} L{x + w / 2:.1f} {peak:.1f} L{x + w + 1.5:.1f} {top + .5:.1f} Z" fill="{roof}"/>']
    if fachwerk:
        t = c["timber"]
        o.append(f'<path d="M{x:.1f} {top + h / 2:.1f} H{x + w:.1f} M{x + w / 3:.1f} {top:.1f} V{base:.1f} '
                 f'M{x + 2 * w / 3:.1f} {top:.1f} V{base:.1f} M{x:.1f} {top + h / 2:.1f} L{x + w / 3:.1f} {top:.1f} '
                 f'M{x + w:.1f} {top + h / 2:.1f} L{x + 2 * w / 3:.1f} {top:.1f}" stroke="{t}" stroke-width=".9"/>')
    for i in range(max(1, int(w // 8))):
        o.append(win(c, theme, x + 3 + i * 8, top + 3, rnd=rnd))
    if rnd.random() < .5:  # chimney with a wisp of smoke
        cx = x + w * .7
        cy = top - (w * .62) * .45
        o.append(f'<rect x="{cx:.1f}" y="{cy - 5:.1f}" width="2.4" height="6" fill="{roof}"/>'
                 f'<path class="smoke" d="M{cx + 1.2:.1f} {cy - 6:.1f} q-3 -4 1 -8 q4 -4 0 -9" fill="none" '
                 f'stroke="{c["smoke"]}" stroke-width="1.8" stroke-linecap="round" '
                 f'style="animation-delay:-{rnd.uniform(0, 6):.1f}s"/>')
    return "".join(o)


def petri(c, theme):
    """St. Petri: square sandstone west tower, tall flared slate spire, steep red nave roof."""
    tx = 470
    o = [  # nave with hipped red-tile roof, to the west of the tower
        f'<rect x="402" y="132" width="58" height="60" fill="{c["stone2"]}"/>',
        f'<path d="M396 133 L414 98 H460 V133 Z" fill="{c["roof"]}"/>',
        f'<path d="M414 98 L405 116" stroke="{c["roof2"]}" stroke-width="1"/>',
        # tower
        f'<rect x="{tx - 11}" y="88" width="22" height="104" fill="{c["stone"]}"/>',
        f'<rect x="{tx + 4}" y="88" width="7" height="104" fill="{c["stone2"]}" opacity=".55"/>',
        f'<rect x="{tx - 11}" y="88" width="22" height="3" fill="{c["stone2"]}"/>',
        win(c, theme, tx - 1.6, 100, 3.2, 7, arched=True),
        win(c, theme, tx - 1.6, 126, 3.2, 8, arched=True),
        # spire: flared foot (the eaves kick out), then a long needle
        f'<path d="M{tx - 14} 89 Q{tx - 9} 86 {tx - 7.5} 76 L{tx} 22 L{tx + 7.5} 76 Q{tx + 9} 86 {tx + 14} 89 Z" '
        f'fill="{c["slate"]}"/>',
        f'<path d="M{tx} 76 L{tx} 24" stroke="{c["sky2"]}" stroke-width=".5" opacity=".25"/>',
        f'<path d="M{tx} 22 V12 M{tx - 2.4} 15.5 H{tx + 2.4}" stroke="{c["slate"]}" stroke-width="1.2"/>',
    ]
    return "".join(o)


def matthaeus(c, theme):
    """St. Matthäus: sandstone tower with clock and a green copper baroque helm."""
    tx = 790
    cu = c["copper"]
    o = [  # nave with dark slate roof, west of the tower
        f'<rect x="716" y="146" width="64" height="46" fill="{c["stone2"]}"/>',
        f'<path d="M711 147 L726 122 H780 V147 Z" fill="{c["roofd"]}"/>',
        # tower
        f'<rect x="{tx - 11}" y="112" width="22" height="80" fill="{c["stone"]}"/>',
        f'<rect x="{tx + 4}" y="112" width="7" height="80" fill="{c["stone2"]}" opacity=".55"/>',
        f'<circle cx="{tx}" cy="122" r="4.2" fill="{c["window"]}" '
        f'stroke="{c["stone2"]}" stroke-width=".8" opacity="{1 if theme == "light" else .7}"/>',
        f'<path d="M{tx} 122 V119.2 M{tx} 122 L{tx + 2} 123" stroke="{c["slate"]}" stroke-width=".8"/>',
        win(c, theme, tx - 1.6, 140, 3.2, 8, arched=True),
        # helm: bell over the tower, lantern, small bell, needle with cross
        f'<path d="M{tx - 13} 113 C{tx - 12} 104 {tx - 4} 103 {tx - 4} 94 H{tx + 4} '
        f'C{tx + 4} 103 {tx + 12} 104 {tx + 13} 113 Z" fill="{cu}"/>',
        f'<rect x="{tx - 4}" y="80" width="8" height="14" fill="{c["stone2"]}"/>',
        f'<rect x="{tx - 1.6}" y="83" width="3.2" height="7" rx="1.6" fill="{c["slate"]}" opacity=".6"/>',
        f'<path d="M{tx - 6} 81 C{tx - 6} 74 {tx - 1.5} 71 {tx - 1.2} 64 H{tx + 1.2} '
        f'C{tx + 1.5} 71 {tx + 6} 74 {tx + 6} 81 Z" fill="{cu}"/>',
        f'<path d="M{tx} 64 V48 M{tx - 2.4} 52 H{tx + 2.4}" stroke="{c["slate"]}" stroke-width="1.2"/>',
    ]
    return "".join(o)


def rathaus(c, theme, rnd):
    """Steep gabled building with a small ridge turret, between the churches."""
    x, base, w = 652, 168, 34
    f = c["roofd"]
    return (f'<rect x="{x}" y="{base - 22}" width="{w}" height="22" fill="{c["stone"]}"/>'
            f'<path d="M{x - 2} {base - 21.5} L{x + w / 2} {base - 46} L{x + w + 2} {base - 21.5} Z" fill="{f}"/>'
            f'<rect x="{x + w / 2 - 2}" y="{base - 56}" width="4" height="10" fill="{f}"/>'
            f'<path d="M{x + w / 2 - 3} {base - 55} L{x + w / 2} {base - 63} L{x + w / 2 + 3} {base - 55} Z" fill="{f}"/>'
            f'<circle cx="{x + w / 2}" cy="{base - 30}" r="2.6" fill="{c["window"]}" opacity=".85"/>'
            + "".join(win(c, theme, x + 4 + i * 7, base - 16, rnd=rnd) for i in range(4)))


def trees(c, rnd, y0, y1, n, x0=300, x1=W, rmin=7, rmax=14):
    """A canopy row: overlapping crowns, each with a lit upper-left edge."""
    o, step = [], (x1 - x0) / n
    for i in range(n):
        x = x0 + i * step + rnd.uniform(-step * .4, step * .4)
        y, r = rnd.uniform(y0, y1), rnd.uniform(rmin, rmax)
        k = rnd.choices(range(6), weights=[5, 5, 4, 4, 1.4, 1])[0]
        base, hi = c["tree"][k], c["hi"][k]
        if rnd.random() < .16:  # poplar
            o.append(f'<ellipse cx="{x:.1f}" cy="{y - r:.1f}" rx="{r * .42:.1f}" ry="{r * 1.55:.1f}" fill="{base}"/>'
                     f'<ellipse cx="{x - r * .12:.1f}" cy="{y - r * 1.35:.1f}" rx="{r * .22:.1f}" ry="{r * .9:.1f}" fill="{hi}"/>')
        else:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{base}"/>'
                     f'<circle cx="{x + r * .55:.1f}" cy="{y + r * .3:.1f}" r="{r * .72:.1f}" fill="{base}"/>'
                     f'<circle cx="{x - r * .28:.1f}" cy="{y - r * .32:.1f}" r="{r * .55:.1f}" fill="{hi}"/>')
    return "".join(o)


def stars(c):
    rnd = random.Random(3 if c["nstars"] > 20 else 8)
    return "".join(f'<circle class="tw" cx="{rnd.uniform(330, W):.0f}" cy="{rnd.uniform(6, 80):.0f}" '
                   f'r="{rnd.uniform(.5, 1.2):.1f}" fill="{c["star"]}" style="animation-delay:-{rnd.uniform(0, 6):.1f}s"/>'
                   for _ in range(c["nstars"]))


def git_constellation(c):
    """Stars joined into a commit graph: main line, a branch, and its merge."""
    main = [(500, 36), (526, 31), (552, 28), (578, 25), (606, 21)]
    branch = [(526, 31), (546, 16), (570, 12), (606, 21)]
    line = lambda pts: "M" + " L".join(f"{x} {y}" for x, y in pts)
    o = [f'<path d="{line(main)}" fill="none" stroke="{c["star"]}" stroke-width=".7" opacity=".38"/>',
         f'<path d="{line(branch)}" fill="none" stroke="{c["star"]}" stroke-width=".7" opacity=".38" stroke-dasharray="2 2"/>']
    for i, (x, y) in enumerate(dict.fromkeys(main + branch)):
        o.append(f'<circle class="tw" cx="{x}" cy="{y}" r="{1.9 if (x, y) == (606, 21) else 1.4}" fill="{c["star"]}" '
                 f'style="animation-delay:-{i * .7:.1f}s"/>')
    return "".join(o)


def roof_cat(c, theme, cx, base):
    """A cat on the ridge, looking at the moon, tail swaying."""
    f = "#23263a" if theme == "light" else "#04060b"
    eye = "#f2c86b"
    return (f'<path class="tail" d="M{cx - 3.4} {base - 1.2} q-6 .5 -5.4 -7.5" fill="none" stroke="{f}" '
            f'stroke-width="1.5" stroke-linecap="round" style="transform-origin:{cx - 3.4}px {base - 1.2}px"/>'
            f'<ellipse cx="{cx}" cy="{base - 4.6}" rx="4" ry="4.8" fill="{f}"/>'
            f'<circle cx="{cx + 2.6}" cy="{base - 10.4}" r="2.9" fill="{f}"/>'
            f'<path d="M{cx + .6} {base - 12} l.5 -3 l1.9 1.9 Z M{cx + 3.1} {base - 12.7} l1.6 -2.6 l.9 2.8 Z" fill="{f}"/>'
            f'<circle cx="{cx + 4.1}" cy="{base - 10.9}" r=".55" fill="{eye}"/>')


def coder_window(c, x, y):
    """The one window lit by a monitor instead of a lamp, cursor blinking."""
    return (f'<circle cx="{x + 2.5}" cy="{y + 2}" r="7" fill="#6fb6ff" opacity=".22"/>'
            f'<rect x="{x}" y="{y}" width="5" height="4" rx=".6" fill="#8cc8ff" filter="url(#lit)"/>'
            f'<rect class="cursor" x="{x + 1.2}" y="{y + 1}" width="1" height="2" fill="#ffffff"/>')


def antenna(c, theme, x, y):
    """A little mast on a roof with a blinking LED and Wi-Fi arcs: the ESP32 corner."""
    f = c["slate"]
    return (f'<path d="M{x} {y} V{y - 13} M{x - 3} {y - 9} H{x + 3} M{x - 2} {y - 5} H{x + 2}" stroke="{f}" stroke-width=".9"/>'
            f'<circle class="led" cx="{x}" cy="{y - 14}" r="1.3" fill="#ff4d4d" filter="url(#lit)"/>'
            + "".join(f'<path class="wave" d="M{x + 3 + i * 2.6} {y - 17 - i * 2} a{4 + i * 3} {4 + i * 3} 0 0 1 0 {6 + i * 4}" '
                      f'fill="none" stroke="{c["star"]}" stroke-width=".7" style="animation-delay:{i * .4:.1f}s"/>'
                      for i in range(3)))


def header(theme, extras=True):
    c = COL[theme]
    style = (".win{animation:flick 9s steps(1) infinite}"
             "@keyframes flick{0%,100%{opacity:1}40%{opacity:.3}55%{opacity:1}}"
             ".tw{animation:tw 6s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.9}50%{opacity:.3}}"
             ".smoke{opacity:.5;animation:smoke 7s ease-in-out infinite}"
             "@keyframes smoke{0%,100%{opacity:.55;transform:translate(0,0)}50%{opacity:.2;transform:translate(3px,-4px)}}"
             ".shoot{opacity:0;animation:shoot 11s ease-out infinite}"
             "@keyframes shoot{0%,86%{opacity:0;transform:translate(0,0)}88%{opacity:1}"
             "96%,100%{opacity:0;transform:translate(-120px,48px)}}"
             ".tail{animation:tail 5s ease-in-out infinite}@keyframes tail{0%,100%{transform:rotate(0)}50%{transform:rotate(-14deg)}}"
             ".cursor{animation:cur 1.1s steps(1) infinite}@keyframes cur{0%,100%{opacity:1}50%{opacity:0}}"
             ".led{animation:led 2.6s steps(1) infinite}@keyframes led{0%,100%{opacity:1}12%{opacity:.15}}"
             ".wave{opacity:0;animation:wave 2.6s ease-out infinite}@keyframes wave{0%{opacity:.6}70%,100%{opacity:0}}"
             ".cloud{animation:drift 90s linear infinite}@keyframes drift{from{transform:translateX(0)}to{transform:translateX(-60px)}}")
    o = [svg_open(W, H, "Carsten from Melle. Illustration: Melle with St. Petri and St. Matthäus "
                        "among red roofs and trees, the Wiehengebirge and the Diedrichsburg behind.", style),
         f'<defs><linearGradient id="sky-{theme}" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0" stop-color="{c["sky1"]}"/><stop offset="1" stop-color="{c["sky2"]}"/></linearGradient>'
         f'<radialGradient id="glow-{theme}"><stop offset="0" stop-color="{c["glow"]}" stop-opacity=".9"/>'
         f'<stop offset="1" stop-color="{c["glow"]}" stop-opacity="0"/></radialGradient>'
         f'<linearGradient id="fade-{theme}" x1="0" y1="0" x2="1" y2="0">'
         f'<stop offset=".3" stop-color="{c["fade"]}" stop-opacity="1"/>'
         f'<stop offset=".47" stop-color="{c["fade"]}" stop-opacity="0"/></linearGradient>'
         f'<linearGradient id="haze-{theme}" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0" stop-color="{c["sky2"]}" stop-opacity="0"/>'
         f'<stop offset="1" stop-color="{c["sky2"]}" stop-opacity=".45"/></linearGradient>'
         f'<filter id="lit" x="-200%" y="-200%" width="500%" height="500%">'
         f'<feGaussianBlur stdDeviation="1.6" result="b"/><feMerge><feMergeNode in="b"/>'
         f'<feMergeNode in="SourceGraphic"/></feMerge></filter>'
         f'<clipPath id="clip-{theme}"><rect width="{W}" height="{H}" rx="14"/></clipPath></defs>',
         f'<g clip-path="url(#clip-{theme})">',
         f'<rect width="{W}" height="{H}" fill="url(#sky-{theme})"/>']
    o.append(f'<radialGradient id="hz-{theme}" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{c["horizon"]}" '
             f'stop-opacity=".55"/><stop offset="1" stop-color="{c["horizon"]}" stop-opacity="0"/></radialGradient>'
             f'<ellipse cx="560" cy="118" rx="360" ry="60" fill="url(#hz-{theme})"/>')
    o.append(stars(c))
    if extras:
        o.append(git_constellation(c))
    o.append(f'<g class="shoot"><path d="M780 18 l-26 10" stroke="{c["star"]}" stroke-width="1.4" '
             f'stroke-linecap="round" opacity=".9"/><circle cx="754" cy="28" r="1.3" fill="{c["star"]}"/></g>')
    if True:
        sx, sy = (845, 40) if theme == "dark" else (820, 46)
        o.append(f'<mask id="cres"><rect width="{W}" height="{H}" fill="#fff"/>'
                 f'<circle cx="{sx + 6}" cy="{sy - 3}" r="11" fill="#000"/></mask>'
                 f'<circle cx="{sx}" cy="{sy}" r="40" fill="url(#glow-{theme})" opacity=".6"/>'
                 f'<circle cx="{sx}" cy="{sy}" r="12" fill="{c["sun"]}" mask="url(#cres)"/>')
    o.append(f'<g class="cloud" opacity="{.8 if theme == "light" else .5}">'
             f'<ellipse cx="640" cy="44" rx="26" ry="6" fill="{c["cloud"]}"/>'
             f'<ellipse cx="652" cy="39" rx="14" ry="7" fill="{c["cloud"]}"/>'
             f'<ellipse cx="560" cy="70" rx="18" ry="4" fill="{c["cloud"]}"/></g>')
    o.append(hills(c, theme))
    o.append(f'<rect y="90" width="{W}" height="70" fill="url(#haze-{theme})"/>')
    rnd = random.Random(21)
    o.append(trees(c, rnd, 138, 150, 40, rmin=5, rmax=9))       # trees behind town
    o.append(petri(c, theme))
    o.append(matthaeus(c, theme))
    o.append(rathaus(c, theme, rnd))
    # houses: back row, then front row, all nested between the churches
    for x, base, w, h, fw in [(488, 160, 22, 14, False), (514, 164, 18, 12, True), (536, 158, 24, 13, False),
                              (566, 163, 20, 12, False), (590, 160, 26, 15, True), (622, 166, 22, 12, False),
                              (690, 166, 20, 13, True), (806, 162, 24, 14, False), (834, 158, 26, 16, True),
                              (862, 164, 22, 12, False), (370, 168, 22, 12, False),
                              (500, 178, 20, 12, True), (548, 182, 24, 13, False), (602, 180, 20, 12, False),
                              (736, 182, 24, 13, True), (820, 184, 22, 12, False)]:
        o.append(house(c, theme, rnd, x, base, w, h, fachwerk=fw))
    if extras:
        o.append(roof_cat(c, theme, 748, 122.4))      # on the ridge of St. Matthäus' nave
        o.append(coder_window(c, 600.5, 134.5))       # gable of the half-timbered house
        o.append(antenna(c, theme, 841, 134))
    # the sea of trees in front
    o.append(trees(c, rnd, 180, 194, 46, rmin=9, rmax=15))
    o.append(trees(c, rnd, 200, 214, 36, rmin=12, rmax=19))
    o.append(f'<rect width="{W}" height="{H}" fill="url(#fade-{theme})"/>')
    o.append(f'<text x="36" y="86" font-size="40" font-weight="700" letter-spacing="-1" fill="{c["text"]}">Carsten</text>'
             f'<text x="38" y="118" font-size="16" fill="{c["muted"]}">Cloud, smart home and ESP32 hardware.</text>'
             f'<path d="M44 133 c-4.4 0 -7 3 -7 6.6 c0 4.6 7 11.4 7 11.4 s7 -6.8 7 -11.4 c0 -3.6 -2.6 -6.6 -7 -6.6 z" '
             f'fill="{"#c9583f" if theme == "light" else "#e07a5f"}" transform="translate(0 -6)"/>'
             f'<circle cx="44" cy="133.6" r="2.4" fill="{c["fade"]}"/>'
             f'<text x="58" y="143" font-size="16" fill="{c["muted"]}">Melle, Osnabrücker Land</text>')
    o.append("</g></svg>")
    return "".join(o)


# ------------------------------------------------------------------- cards

def chip(x, y, label, t, dot=None):
    w = len(label) * 6.7 + (34 if dot else 22)
    out = f'<rect x="{x}" y="{y}" width="{w:.0f}" height="24" rx="12" fill="{t["chip"]}"/>'
    tx = x + 11
    if dot:
        out += f'<circle cx="{x + 15}" cy="{y + 12}" r="4.5" fill="{dot}"/>'
        tx = x + 25
    return out + f'<text x="{tx}" y="{y + 16.5}" font-size="12" fill="{t["muted"]}">{esc(label)}</text>', w


def card(theme, p, meta):
    t = THEMES[theme]
    w, h = 430, 150
    o = [svg_open(w, h, f'{p["title"]}: {" ".join(p["lines"])}'),
         f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="{t["card"]}" stroke="{t["border"]}"/>',
         f'<text x="22" y="40" font-size="19" font-weight="650" fill="{t["text"]}">{esc(p["title"])}</text>']
    if meta["stars"]:
        o.append(f'<text x="{w - 22}" y="39" font-size="13" text-anchor="end" fill="{t["muted"]}">★ {meta["stars"]}</text>')
    for i, line in enumerate(p["lines"]):
        o.append(f'<text x="22" y="{68 + i * 20}" font-size="13.5" fill="{t["muted"]}">{esc(line)}</text>')
    x = 22
    labels = [(meta["language"], LANG_COLORS.get(meta["language"]))] if meta["language"] else []
    labels += [(e, None) for e in p["extra"] if e != meta["language"]]
    if meta["license"]:
        labels.append((meta["license"], None))
    for label, dot in labels:
        s, cw = chip(x, 108, label, t, dot)
        o.append(s)
        x += cw + 8
    o.append("</svg>")
    return "".join(o)


DONATE = [
    dict(slug="donate-msf", label="Ärzte ohne Grenzen", sub="Medical aid where it is needed most",
         url="https://www.aerzte-ohne-grenzen.de/spenden", dot="#e2231a"),
    dict(slug="donate-greenpeace", label="Greenpeace", sub="Protecting climate, forests and oceans",
         url="https://www.greenpeace.de/spenden", dot="#5aaa1e"),
]


def donate_pill(theme, d):
    """A small button: heart in the charity's colour, name and one line."""
    t = THEMES[theme]
    w, h = 430, 64
    heart = ("M0 4 C0 0 5 -2 7 2 C9 -2 14 0 14 4 C14 9 7 13 7 13 C7 13 0 9 0 4 Z")
    return (svg_open(w, h, f'Donate to {d["label"]}: {d["sub"]}',
                     ".beat{animation:beat 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
                     "@keyframes beat{0%,100%{transform:scale(1)}12%{transform:scale(1.15)}24%{transform:scale(1)}}")
            + f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="32" fill="{t["card"]}" stroke="{t["border"]}"/>'
            f'<g transform="translate(24 23.5) scale(1.25)"><path class="beat" d="{heart}" fill="{d["dot"]}"/></g>'
            f'<text x="56" y="29" font-size="16" font-weight="650" fill="{t["text"]}">{esc(d["label"])}</text>'
            f'<text x="56" y="48" font-size="12.5" fill="{t["muted"]}">{esc(d["sub"])}</text>'
            f'<text x="{w - 26}" y="38" font-size="18" text-anchor="end" fill="{t["muted"]}">→</text></svg>')


def all_projects_banner(theme, n_repos, n_stars):
    """Full-width link to the repository list, with a row of tiny houses as a nod to the header."""
    t = THEMES[theme]
    w, h = 880, 64
    o = [svg_open(w, h, f"All {n_repos} public projects on GitHub"),
         f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="{t["card"]}" stroke="{t["border"]}"/>',
         f'<text x="26" y="39" font-size="17" font-weight="650" fill="{t["text"]}">All projects</text>',
         f'<text x="134" y="39" font-size="14" fill="{t["muted"]}">{n_repos} public repositories · ★ {n_stars}</text>']
    rnd = random.Random(5)
    x = 560
    while x < w - 70:  # little skyline, roofs in the header's red, one lit window each
        hw, hh = rnd.uniform(12, 18), rnd.uniform(9, 14)
        base = h - 14
        o.append(f'<rect x="{x:.1f}" y="{base - hh:.1f}" width="{hw:.1f}" height="{hh:.1f}" fill="{t["border"]}"/>'
                 f'<path d="M{x - 1:.1f} {base - hh:.1f} L{x + hw / 2:.1f} {base - hh - hw * .55:.1f} '
                 f'L{x + hw + 1:.1f} {base - hh:.1f} Z" fill="{"#b8503a" if theme == "light" else "#7a3a30"}"/>'
                 f'<rect x="{x + hw / 2 - 1.3:.1f}" y="{base - hh + 3:.1f}" width="2.6" height="3" fill="#f2c86b"/>')
        x += hw + rnd.uniform(4, 9)
    o.append(f'<text x="{w - 26}" y="40" font-size="20" text-anchor="end" fill="{t["muted"]}">→</text></svg>')
    return "".join(o)


def repo_meta(repo):
    r = gh("api", f"repos/{repo}")
    lic = (r.get("license") or {}).get("spdx_id")
    return dict(language=r.get("language"), stars=r.get("stargazers_count", 0),
                license=None if lic in (None, "NOASSERTION") else lic)


def main():
    ASSETS.mkdir(exist_ok=True)
    metas = [repo_meta(p["repo"]) for p in PROJECTS]
    repos = [r for r in gh("api", f"users/{USER}/repos", "--paginate") if not r["fork"] and r["name"] not in (USER, ".github")]
    n_repos, n_stars = len(repos), sum(r["stargazers_count"] for r in repos)
    for theme in THEMES:
        (ASSETS / f"header-{theme}.svg").write_text(header(theme))
        HOMEPAGE.mkdir(parents=True, exist_ok=True)
        (HOMEPAGE / f"header-{theme}.svg").write_text(header(theme, extras=False))
        for p, meta in zip(PROJECTS, metas):
            (ASSETS / f'{p["repo"].split("/")[1]}-{theme}.svg').write_text(card(theme, p, meta))
        (ASSETS / f"all-projects-{theme}.svg").write_text(all_projects_banner(theme, n_repos, n_stars))
        for d in DONATE:
            (ASSETS / f'{d["slug"]}-{theme}.svg').write_text(donate_pill(theme, d))
    print("assets written")


if __name__ == "__main__":
    main()
