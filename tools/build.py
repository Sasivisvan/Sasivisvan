"""Draws the images for the profile page, as glass boxes of black and white ink.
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
BODY = Face('geist.woff2', wght=450)
PAPER = dict(bg='#f2efe6', fg='#0d0d12', dim='#6b6962', rule='#b9b5aa', a='#0d0d12', b='#0d0d12')
INK = dict(bg='#0b0b0d', fg='#f2efe6', dim='#a3a099', rule='#45443f', a='#f2efe6', b='#f2efe6')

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

def wave(w, h, y, amp, L):
    n = int((w + 2 * L) / (L / 2)) + 2
    return f'M{-L} {h+20}V{y}' + ''.join(f'q{L/4:g} {-amp if i % 2 else amp} {L/2:g} 0' for i in range(n)) + f'V{h+20}Z'

def box(w, h, c, y, words, title, art='', L=300, amp=22, bubbles=5, t=9):
    """A glass box with ink up to y. `words` is a function of (colour, dim colour): it is drawn dark above the ink and light under it."""
    r = random.Random(title); front, back = wave(w, h, y, amp, L), wave(w, h, y - 5, -amp * 1.25, L)
    b = f'<clipPath id="g"><rect x="2" y="2" width="{w-4}" height="{h-4}" rx="30"/></clipPath><clipPath id="w"><path class="w" d="{front}"/></clipPath>'
    b += f'<g clip-path="url(#g)"><rect width="{w}" height="{h}" fill="{c["bg"]}"/>{art}{words(c["fg"], c["dim"])}<path class="v" fill="{c["fg"]}" opacity=".28" d="{back}"/><path class="w" fill="{c["fg"]}" d="{front}"/>'
    for i in range(bubbles):
        b += f'<circle class="u" style="--h:{-(h - y - 40):.0f}px;animation-delay:{-r.random() * 9:.1f}s" cx="{r.choice((e := r.uniform(14, 40 if w > 700 else 23), w - e)):.0f}" cy="{h-16}" r="{r.uniform(3, 7):.1f}" fill="none" stroke="{c["bg"]}" stroke-width="2"/>'
    b += f'<g clip-path="url(#w)">{words(c["bg"], c["cut"])}</g></g><rect x="2" y="2" width="{w-4}" height="{h-4}" rx="30" fill="none" stroke="{c["fg"]}" stroke-width="3.5"/>'
    css = (f'@keyframes w{{to{{transform:translateX({L}px)}}}}.w,.v{{animation:w {t}s linear infinite}}.v{{animation-duration:{t*1.4:.1f}s;animation-direction:reverse}}'
           '@keyframes u{0%{transform:translateY(0);opacity:0}12%,85%{opacity:.8}100%{transform:translateY(var(--h));opacity:0}}.u{opacity:0;animation:u 9s ease-in infinite}' + BREATHE)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title}"><title>{title}</title>'
            f'<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{b}</svg>')

def wrap(face, t, size, width):
    out = ['']
    for word in t.split():
        line = f'{out[-1]} {word}'.strip()
        if face.width(line, size) > width and out[-1]: out.append(word)
        else: out[-1] = line
    return out
def para(t, x, y, size, width, col, lead=1.42):
    ls = wrap(BODY, t, size, width); return ''.join(BODY.text(l, x, y + i * size * lead, size, col) for i, l in enumerate(ls)), y + len(ls) * size * lead

def hero(c):
    w, h = 1200, 740; art, P = globe(800, 196, 158, c)
    art += MONO.text('CHENNAI, INDIA', 52, 66, 19, c['dim'], track=2.2)
    for label, note, y in (('A. AGENTS', 'that get the right context', 128), ('B. SERVERS', 'that survive being killed', 206), ('C. PHONE APPS', 'that people open every day', 284)):
        near = min(P, key=lambda p: abs(196 - 158 * p[1] - (y - 6)) + 158 * (p[0] + 1) * .6); tx, ty = 800 + 158 * near[0], 196 - 158 * near[1]
        art += MONO.text(label, 470, y, 18, c['fg'], 'end', 1.8) + SERIF.text(note, 470, y + 28, 28, c['fg'], 'end') + f'<path fill="none" stroke="{c["fg"]}" stroke-width="1.4" d="M484 {y-6}H{(484+tx)/2:.0f}L{tx:.1f} {ty:.1f}"/>'
    size = 1088 / DISP.width('SASI VISVAN', 100) * 100
    words = lambda col, dim: DISP.text('SASI VISVAN', 52, 588, size, col) + SERIF.text('I build it, then I try to break it.', 56, 676, 50, col)
    return box(w, h, c, 500, words, 'Sasi Visvan. I build it, then I try to break it.', art, L=400, amp=34, bubbles=9)

def job(c, tag, name, lines, stats, points, art, title):
    def words(col, dim):
        b = MONO.text(tag, 52, 72, 19, dim, track=2.2) + DISP.text(name, 49, 216, 122, col) + ''.join(SERIF.text(t, 52, 270 + i * 42, 40, col) for i, t in enumerate(lines))
        for i, (v, l) in enumerate(stats): b += DISP.text(v, 52 + i * 372, 482, 66, col) + MONO.text(l, 52 + i * 372, 518, 21, dim)
        y = 594
        for t in points: b += f'<circle cx="62" cy="{y-10:.0f}" r="6" fill="{col}"/>'; d, y = para(t, 88, y, 30, 1050, col); b += d; y += 14
        words.h = y; return b
    words('', ''); return box(1200, round(words.h + 8), c, 392, words, title + ' ' + ' '.join(points), art, bubbles=8)

def card(c, name, line, v, l):
    def words(col, dim):
        size = min(64, 510 / DISP.width(name, 100) * 100)
        return DISP.text(name, 36, 90, size, col) + SERIF.text(line, 38, 133, 32, col) + DISP.text(v, 37, 224, 50, col) + MONO.text(l, 37 + DISP.width(v, 50) + 18, 222, 19.5, dim) + f'<path fill="none" stroke="{col}" stroke-width="3" d="M530 222l20-20m-15 0h15v15"/>'
    return box(590, 262, c, 166, words, f'{name}. {line} {v} {l}.', L=240, amp=16, bubbles=2)

def bar(c, t, note=''):
    words = lambda col, dim: DISP.text(t, 50, 106, 84, col) + (SERIF.text(note, 1146, 78, 36, col, 'end') if note else '')
    return box(1200, 150, c, 104, words, f'{t}. {note}'.strip(), amp=20, bubbles=0)
def note(c, tag, t, w=1200, size=33, h=0, arrow=False):
    def words(col, dim):
        b = MONO.text(tag, 40 if w < 700 else 52, 54, 21, col, track=2.2); d, words.h = para(t, 40 if w < 700 else 52, 132, size, w - (80 if w < 700 else 104), col)
        return b + d + (f'<path fill="none" stroke="{col}" stroke-width="3" d="M{w-60} 54l20-20m-15 0h15v15"/>' if arrow else '')
    words('', ''); return box(w, h or round(words.h + 4), c, 82, words, f'{tag.capitalize()}. {t}', L=300 if w > 700 else 240, amp=18, bubbles=3)
def pill(c, t): return box(290, 92, c, 17, lambda col, dim: DISP.text(t, 145, 61, min(43, 236 / DISP.width(t, 100) * 100), col, 'middle'), t, L=145, amp=11, bubbles=0, t=5)

CARDS = dict(codegraph=('CODEGRAPH-CONTEXT', 'It remembers what calls what.', '0.794', 'file recall on 449 commits'), sentinel=('MCP SENTINEL', 'It reads the fine print first.', '0.923', 'precision, 18 blind cases'),
             stepledger=('STEPLEDGER', 'Kill it halfway. It carries on.', '3,396', 'workers killed mid-run'), voidchat=('VOID CHAT', 'One voice in, a thousand out.', '50,000', 'messages per second'),
             frost=('FROST ALERT', 'One call at dusk, scored at dawn.', '6,780', 'evenings called blind'), glass=('GLASS MORPHISM', 'A window that bends what is behind.', '607', 'npm downloads, early weeks'))
PILLS = dict(portfolio='PORTFOLIO', linkedin='LINKEDIN', leetcode='LEETCODE', codeforces='CODEFORCES', npm='NPM', huggingface='HUGGING FACE', email='EMAIL', projects='ALL PROJECTS', specimen='SPECIMEN', octo='OCTO', sumi='SUMI INK', lamp='FOLLOW THE LAMP')
for mode, c in (('light', dict(PAPER, cut='#b9b5aa')), ('dark', dict(INK, cut='#55534e'))):
    files = {'hero': hero(c),
        'about': note(c, 'HELLO', 'I study computer science and AI at Amrita Vishwa Vidyapeetham, Chennai. I build agents, servers and phone apps, then test them until I know where they fail. I like working in a team, I\u2019m happy to help anyone who is stuck, and I take on work I haven\u2019t done before so I keep learning.'),
        'nexrova': job(c, 'AI AND BACKEND ENGINEERING · JUN 2026 TO NOW', 'NEXROVA', ['Company software on AWS,', 'and the phone app its team opens daily.'], [('30+', 'people use it every day'), ('100', 'users overall'), ('AWS EC2', 'tests pass, then it ships')],
            ['A CRM with an Android app: FastAPI and MySQL behind, Flutter in front. I share it with a small team.', 'A bank-statement analyser that traces every number back to a transaction, and a WhatsApp bot that turns photographed lists into clean spreadsheets.', 'Delivery on AWS EC2 through GitHub Actions. Tests run before every deploy.'], crowd(934, 226, 88, c), 'Nexrova. Company software on AWS and the phone app its team opens daily. 30+ daily users, 100 overall.'),
        'tantrotsav': job(c, 'EVENT PLATFORM DEVELOPER · SINCE DEC 2025', 'TANTROTSAV', ['The platform that runs', 'my college fest\u2019s contests.'], [('150+', 'people playing at once'), ('3', 'events in its first year'), ('1,132', 'answers in one snapshot')],
            ['The platform that manages our college fest\u2019s online contests: logins, questions, timers, code judging and results. Built with a teammate.', 'Next.js on Vercel, MongoDB Atlas, and Judge0 on AWS EC2 to run submitted code safely.', 'Rebuilt in December 2026 for the next fest, with eight contests and teams of two.'], fest(748, 90, 398, 262, c), 'Tantrotsav. The platform that runs my college fest\u2019s contests. 150+ people at once.'),
        'bar-work': bar(c, 'WORK'), 'bar-built': bar(c, 'ALSO BUILT'), 'bar-me': bar(c, 'ABOUT ME'), 'bar-ways': bar(c, 'FOUR WAYS', 'The same work, told in four designs.'),
        'all': note(c, 'ALL 56 PROJECTS', 'Every project, with what failed and who did what. Many were built with AI coding tools, and their pages say so.', arrow=True),
        'studying': note(c, 'STUDYING', 'B.Tech in Computer Science and Engineering (Artificial Intelligence) at Amrita Vishwa Vidyapeetham, Chennai, 2024 to 2028. CGPA 8.71.', 590, 28, 330),
        'certified': note(c, 'CERTIFIED', 'Top 1% in NPTEL\u2019s Data Structures and Algorithms using Python, with 92%. Python, Java and Machine Learning through Infosys Springboard.', 590, 28, 330),
        'on-npm': note(c, 'PUBLISHED ON NPM', 'glass-morphism, a window that bends what is behind it.', 590, 28, 250, True),
        'on-hf': note(c, 'ON HUGGING FACE', 'A coral reef health demo, built with a team of four.', 590, 28, 250, True),
        **{k: card(c, *v) for k, v in CARDS.items()}, **{'go-' + k: pill(c, v) for k, v in PILLS.items()}}
    for k, s in files.items(): open(os.path.join(OUT, f'{k}-{mode}.svg'), 'w').write(s)
    print(mode, len(files), 'images', sum(map(len, files.values())) // 1024, 'kB')

import json
def outline(face, chars):
    out = {}
    for ch in chars:
        g, w, k = face.run(ch, 100); pen = SVGPathPen(face.glyphs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'))
        face.glyphs[g[0][0]].draw(TransformPen(pen, (k, 0, 0, -k, 0, 0))); out[ch] = [round(w, 2), pen.getCommands()]
    return out
UP = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ,.·'
json.dump(dict(disp=outline(DISP, UP), mono=outline(MONO, UP), serif=outline(SERIF, UP + 'abcdefghijklmnopqrstuvwxyz')), open(os.path.join(HERE, 'glyphs.json'), 'w'), separators=(',', ':'))
