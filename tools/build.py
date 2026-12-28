"""Draws the images for the profile page, in the two inks of sasi-visvan-specimen.vercel.app.
Run:  uv run --with fonttools --with brotli --with uharfbuzz python tools/build.py <folder with the site's woff2 fonts>
Lettering is converted to outlines, so nothing depends on fonts being available."""
import io, math, os, random, sys
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'assets')
SRC = sys.argv[1]

class Face:
    def __init__(s, file, **axes):
        f = TTFont(os.path.join(SRC, file))
        if 'fvar' in f:
            f = instantiateVariableFont(f, {a.axisTag: axes.get(a.axisTag, a.defaultValue) for a in f['fvar'].axes})
        f.flavor = None; b = io.BytesIO(); f.save(b)
        s.f, s.glyphs, s.order, s.upm = f, f.getGlyphSet(), f.getGlyphOrder(), f['head'].unitsPerEm
        s.hb = hb.Font(hb.Face(b.getvalue()))
    def run(s, text, size, track=0):
        buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties(); hb.shape(s.hb, buf, {'kern': True})
        k, x, out = size / s.upm, 0, []
        for i, p in zip(buf.glyph_infos, buf.glyph_positions):
            assert i.codepoint, f'no glyph in {text!r}'
            out.append((s.order[i.codepoint], x + p.x_offset * k)); x += p.x_advance * k + track
        return out, x - track, k
    def text(s, t, x, y, size, fill, anchor='start', track=0):
        g, w, k = s.run(t, size, track); x -= {'start': 0, 'middle': w / 2, 'end': w}[anchor]
        pen = SVGPathPen(s.glyphs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'))
        for name, gx in g: s.glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, x + gx, y)))
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'
    def width(s, t, size, track=0): return s.run(t, size, track)[1]

DISP, SERIF, MONO = Face('bricolage.woff2', wght=800, wdth=75), Face('instrument-serif-italic.woff2'), Face('geist-mono.woff2', wght=500)
PAPER = dict(bg='#f2efe6', fg='#0d0d12', dim='#6b6962', rule='#b9b5aa', a='#1f3de0', b='#d9401c')
INK = dict(bg='#0b0b0d', fg='#f2efe6', dim='#a3a099', rule='#45443f', a='#ffc21a', b='#19b5cd')

def dots(pts, col, r, extra=''):
    """Thousands of dots as one path of zero-length strokes with round caps."""
    return f'<path fill="none" stroke="{col}" stroke-width="{r}" stroke-linecap="round" {extra}d="' + ''.join(f'M{x:.1f} {y:.1f}h0' for x, y in pts) + '"/>'
def marks(w, h, c):
    return ''.join(f'<path stroke="{c["dim"]}" stroke-width="1.5" d="M{x-8} {y}h16M{x} {y-8}v16"/>' for x in (24, w - 24) for y in (24, h - 24))
def page(w, h, c, body, title, css=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title}"><title>{title}</title>'
            f'<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style><rect width="{w}" height="{h}" fill="{c["bg"]}"/>{body}</svg>')
def turn(p, yaw, tilt):
    x, y, z = p; x, z = x * math.cos(yaw) + z * math.sin(yaw), z * math.cos(yaw) - x * math.sin(yaw)
    return x, y * math.cos(tilt) - z * math.sin(tilt), z * math.cos(tilt) + y * math.sin(tilt)
BREATHE = '@keyframes b{50%{opacity:.35}}.p1,.p2,.p3{animation:b 7s ease-in-out infinite}.p2{animation-delay:-2.3s}.p3{animation-delay:-4.6s}'

def globe(cx, cy, R, c):
    """A network of parts: nodes on a ball, joined to their neighbours."""
    r = random.Random(7); n = 46; P = []
    for i in range(n):
        y = 1 - 2 * (i + .5) / n; q = math.sqrt(1 - y * y); a = i * 2.39996; k = .72 + r.random() * .32
        P.append(turn((math.cos(a) * q * k, y * k, math.sin(a) * q * k), .5, .3))
    edges = {tuple(sorted((i, j))) for i in range(n) for j in sorted(range(n), key=lambda j: math.dist(P[i], P[j]))[1:4]}
    line, hot = [], [[], [], []]
    for i, j in edges:
        L = math.dist(P[i], P[j]) * R
        for _ in range(int(L / 2.6)):
            u = r.random(); line.append((cx + R * (P[i][0] + (P[j][0] - P[i][0]) * u) + r.gauss(0, .7), cy - R * (P[i][1] + (P[j][1] - P[i][1]) * u) + r.gauss(0, .7)))
    for i, p in enumerate(P):
        s = 5 + (i * 7 % 5) * 2.6 + p[2] * 3
        for _ in range(int(s * 6)):
            a, q = r.random() * math.tau, math.sqrt(r.random()) * s; hot[i % 3].append((cx + R * p[0] + math.cos(a) * q, cy - R * p[1] + math.sin(a) * q))
    return dots(line, c['fg'], 1.7) + ''.join(dots(h, c['a'], 2.2, f'class="p{k+1}" ') for k, h in enumerate(hot)), P

def crowd(cx, cy, S, c):
    """A hundred people in rows. The ringed ones are in today."""
    r = random.Random(3); on = {i for i in range(100) if (i * 37) % 100 < 32}; body, ring = [], [[], [], []]
    for i in range(100):
        X, Z = (i % 10 - 4.5) * .34, (i // 10 - 4.5) * .34
        def put(x, y, z): q = turn((x, y, z), .72, .62); return cx + q[0] * S, cy - q[1] * S
        for _ in range(17):
            a, u = r.random() * math.tau, r.random() * 2 - 1; q = math.sqrt(1 - u * u) * .062; body.append(put(X + math.cos(a) * q, .2 + u * .062, Z + math.sin(a) * q))
        for _ in range(24):
            a, h = r.random() * math.tau, r.random(); q = .1 * math.sqrt(1 - h * h * .8); body.append(put(X + math.cos(a) * q, -.16 + h * .27, Z + math.sin(a) * q))
        if i in on:
            for k in range(30): a = k / 30 * math.tau; ring[i % 3].append(put(X + math.cos(a) * .15, -.16, Z + math.sin(a) * .15))
    return dots(body, c['fg'], 1.7) + ''.join(dots(h, c['a'], 2.4, f'class="p{k+1}" ') for k, h in enumerate(ring))

def fest(x0, y0, w, h, c):
    """A festival night: fireworks, strings of lanterns and the crowd below."""
    r = random.Random(11); fg, hot = [], [[], [], []]
    for k, (fx, fy, R, n) in enumerate([(.36, .3, 118, 26), (.74, .25, 92, 22), (.57, .52, 62, 18)]):
        for i in range(n):
            a = i / n * math.tau
            for _ in range(int(R * .55)):
                u = .14 + .86 * r.random() ** .7; q = R * u * (1 if i % 2 else .78); p = (x0 + fx * w + math.cos(a) * q, y0 + fy * h + math.sin(a) * q + 20 * u * u)
                (hot[k] if u > .66 else fg).append((p[0] + r.gauss(0, .8), p[1] + r.gauss(0, .8)))
    for y, dip, n in ((.6, 34, 8), (.7, 42, 10)):
        f = lambda t: (x0 + t * w, y0 + y * h + math.sin(t * math.pi) * dip)
        fg += [f(r.random()) for _ in range(210)]
        for i in range(1, n):
            lx, ly = f(i / n)
            for _ in range(46): a, q = r.random() * math.tau, math.sqrt(r.random()); hot[i % 3].append((lx + math.cos(a) * q * 7, ly + 13 + math.sin(a) * q * 10))
    for row in range(3):
        for i in range(21):
            px, py = x0 + (i + .5 * (row % 2)) / 20.5 * w, y0 + h * .91 + row * 15
            for _ in range(17): a, q = r.random() * math.tau, math.sqrt(r.random()) * 5.5; fg.append((px + math.cos(a) * q, py - 11 + math.sin(a) * q))
            for _ in range(17): fg.append((px + r.uniform(-9, 9), py + r.uniform(-3, 7)))
    return dots(fg, c['fg'], 1.7) + ''.join(dots(q, c['a'], 2.2, f'class="p{k+1}" ') for k, q in enumerate(hot))

def edge(w, y, h, c, other):
    """The next plate's ink creeping up, with its blue bleed."""
    def d(ph, up): return f'M-40 {h+20}' + ''.join(f'L{x} {y - up + 9 * math.sin(x / 97 + ph) + 6 * math.sin(x / 41 + ph * 2.1) + 4 * math.sin(x / 193 - ph):.1f}' for x in range(-40, w + 41, 14)) + f'V{h+20}Z'
    return (f'<g class="e"><path fill="{c["a"]}" opacity=".28" d="{d(.4, 13)}"/><path fill="{c["a"]}" opacity=".55" d="{d(.5, 6)}"/><path fill="{other["bg"]}" d="{d(.6, 0)}"/></g>',
            '@keyframes e{50%{transform:translateX(-26px)}}.e{animation:e 14s ease-in-out infinite}')

def hero(c, o):
    w, h = 1200, 720; art, P = globe(800, 196, 158, c); b = marks(w, h, c) + art
    b += MONO.text('PLATE I · CHENNAI, INDIA', 52, 66, 17, c['dim'], track=2.2)
    for label, note, y, i in (('A. AGENTS', 'that get the right context', 128, 9), ('B. SERVERS', 'that survive being killed', 206, 21), ('C. PHONE APPS', 'that people open every day', 284, 33)):
        near = min(P, key=lambda p: abs(196 - 158 * p[1] - (y - 6)) + 158 * (p[0] + 1) * .6); tx, ty = 800 + 158 * near[0], 196 - 158 * near[1]
        b += MONO.text(label, 470, y, 17, c['a'], 'end', 1.8) + SERIF.text(note, 470, y + 26, 25, c['fg'], 'end') + f'<path fill="none" stroke="{c["fg"]}" stroke-width="1.4" d="M484 {y-6}H{(484+tx)/2:.0f}L{tx:.1f} {ty:.1f}"/>'
    size, base = 1096 / DISP.width('SASI VISVAN', 100) * 100, 574
    b += DISP.text('SASI VISVAN', 48, base, size, c['fg'])
    b += f'<path stroke="{c["fg"]}" stroke-width="1.5" d="M52 {base+26:.0f}H1148"/>' + SERIF.text('I build it, then I try to break it.', 52, base + 72, 42, c['a'])
    e, css = edge(w, h - 14, h, c, o); return page(w, h, c, b + e, 'Sasi Visvan. I build it, then I try to break it.', BREATHE + css)

def job(c, o, plate, tag, name, lines, stats, art, title, last=False):
    w, h = 1200, 520; b = marks(w, h, c) + art + MONO.text(plate, 52, 66, 17, c['dim'], track=2.2) + MONO.text(tag, 1148, 66, 17, c['dim'], 'end', 2.2)
    b += DISP.text(name, 49, 216, 122, c['fg']) + ''.join(SERIF.text(t, 52, 268 + i * 40, 38, c['a']) for i, t in enumerate(lines)) + f'<path stroke="{c["rule"]}" stroke-width="1.5" d="M52 374H1148"/>'
    for i, (v, l) in enumerate(stats):
        x = 52 + i * 372; b += DISP.text(v, x, 438, 62, c['fg']) + MONO.text(l, x, 472, 21, c['dim'])
        if i: b += f'<path stroke="{c["rule"]}" stroke-width="1.5" d="M{x-26} 374V478"/>'
    if last: return page(w, h, c, b, title, BREATHE)
    e, css = edge(w, h - 12, h, c, o); return page(w, h, c, b + e, title, BREATHE + css)

def card(c, name, line, v, l):
    w, h = 590, 250; b = f'<rect x="1" y="1" width="{w-2}" height="{h-2}" fill="none" stroke="{c["rule"]}" stroke-width="1.5"/>'
    size = min(64, 520 / DISP.width(name, 100) * 100)
    b += DISP.text(name, 32, 86, size, c['fg']) + SERIF.text(line, 34, 128, 30, c['a']) + f'<path stroke="{c["rule"]}" stroke-width="1.5" d="M34 160H{w-34}"/>'
    b += DISP.text(v, 33, 215, 46, c['fg']) + MONO.text(l, 33 + DISP.width(v, 46) + 18, 213, 19.5, c['dim'])
    return page(w, h, c, b + f'<path fill="none" stroke="{c["b"]}" stroke-width="2.5" d="M{w-56} 215l20-20m-15 0h15v15"/>', f'{name}. {line} {v} {l}.')

CARDS = dict(codegraph=('CODEGRAPH-CONTEXT', 'It remembers what calls what.', '0.794', 'file recall on 449 commits'), sentinel=('MCP SENTINEL', 'It reads the fine print first.', '0.923', 'precision, 18 blind cases'),
             stepledger=('STEPLEDGER', 'Kill it halfway. It carries on.', '3,396', 'workers killed mid-run'), voidchat=('VOID CHAT', 'One voice in, a thousand out.', '50,000', 'messages per second'),
             frost=('FROST ALERT', 'One call at dusk, scored at dawn.', '6,780', 'evenings called blind'), glass=('GLASS MORPHISM', 'A window that bends what is behind.', '607', 'npm downloads, early weeks'))
for mode, c, o in (('light', PAPER, INK), ('dark', INK, PAPER)):
    files = {'hero': hero(c, o),
        'nexrova': job(o, c, 'PLATE II', 'WORK · JUN 2026 TO NOW', 'NEXROVA', ['Company software on AWS,', 'and the phone app its team opens daily.'], [('30+', 'people use it every day'), ('100', 'users overall'), ('AWS EC2', 'tests pass, then it ships')], crowd(934, 226, 88, o), 'Nexrova. Company software on AWS and the phone app its team opens daily. 30+ daily users, 100 overall.'),
        'tantrotsav': job(c, o, 'PLATE III', 'WORK · SINCE DEC 2025', 'TANTROTSAV', ['The platform that runs', 'my college fest\u2019s contests.'], [('150+', 'people playing at once'), ('3', 'events in its first year'), ('1,132', 'answers in one snapshot')], fest(748, 84, 398, 274, c), 'Tantrotsav. The platform that runs my college fest\u2019s contests. 150+ people at once.', True),
        **{k: card(c, *v) for k, v in CARDS.items()}}
    for k, s in files.items():
        open(os.path.join(OUT, f'{k}-{mode}.svg'), 'w').write(s); print(k, mode, len(s) // 1024, 'kB')

import json
def outline(face, chars):
    out = {}
    for ch in chars:
        g, w, k = face.run(ch, 100); pen = SVGPathPen(face.glyphs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'))
        face.glyphs[g[0][0]].draw(TransformPen(pen, (k, 0, 0, -k, 0, 0))); out[ch] = [round(w, 2), pen.getCommands()]
    return out
UP = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ,.·'
json.dump(dict(disp=outline(DISP, UP), mono=outline(MONO, UP), serif=outline(SERIF, UP + 'abcdefghijklmnopqrstuvwxyz')), open(os.path.join(HERE, 'glyphs.json'), 'w'), separators=(',', ':'))
