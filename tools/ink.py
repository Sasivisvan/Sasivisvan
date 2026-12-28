"""Draws the last year of public contributions as ink, squirted by a small octopus.
Needs only Python. It reads the same calendar any visitor sees on the profile."""
import html, json, math, os, random, re, sys, urllib.request
from datetime import date
HERE = os.path.dirname(os.path.abspath(__file__)); USER = os.environ.get('PROFILE_USER', 'Sasivisvan')
G = json.load(open(os.path.join(HERE, 'glyphs.json')))
PAPER = dict(bg='#f2efe6', fg='#0d0d12', dim='#6b6962', cell='#e0dbcd', a='#0d0d12', ink=['#b0aca1', '#7d7a72', '#45443f', '#0d0d12'])
INK = dict(bg='#0b0b0d', fg='#f2efe6', dim='#a3a099', cell='#1f1f1d', a='#f2efe6', ink=['#55534e', '#8b8880', '#c4c0b5', '#f2efe6'])

def days():
    req = urllib.request.Request(f'https://github.com/users/{USER}/contributions', headers={'User-Agent': 'profile-readme', 'X-Requested-With': 'XMLHttpRequest'})
    page = urllib.request.urlopen(req, timeout=30).read().decode()
    tips = {i: html.unescape(t) for i, t in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)', page)}; out = []
    for td in re.findall(r'<td[^>]*data-date=[^>]*>', page):
        at = dict(re.findall(r'([\w-]+)="([^"]*)"', td)); n = re.match(r'([\d,]+) contribution', tips.get(at.get('id', ''), ''))
        out.append((date.fromisoformat(at['data-date']), int(at['data-level']), int(n[1].replace(',', '')) if n else 0))
    if len(out) < 300: sys.exit(f'only {len(out)} days found: the page has changed, so the old drawing is kept')
    return sorted(out)

def text(face, t, x, y, size, col, end=False, track=0):
    k, d = size / 100, []; w = sum(G[face][ch][0] * k + track for ch in t) - track; x -= w if end else 0
    for ch in t:
        adv, p = G[face][ch]
        if p: d.append(f'<path transform="translate({x:.1f} {y}) scale({k:.3f})" d="{p}"/>')
        x += adv * k + track
    return f'<g fill="{col}">' + ''.join(d) + '</g>'

def blot(r, R):
    """An uneven drop of ink: eight points round a circle, joined smoothly."""
    q = [(math.cos(i / 8 * math.tau) * R * r.uniform(.84, 1.13), math.sin(i / 8 * math.tau) * R * r.uniform(.84, 1.13)) for i in range(8)]
    mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); s = mid(q[-1], q[0]); d = f'M{s[0]:.1f} {s[1]:.1f}'
    for i in range(8): m = mid(q[i], q[(i + 1) % 8]); d += f'Q{q[i][0]:.1f} {q[i][1]:.1f} {m[0]:.1f} {m[1]:.1f}'
    return d + 'Z'

def octopus(c):
    """Swims to the right, arms trailing."""
    arms = ''
    for i in range(8):
        y = -17 + i * 4.9; bend = (i - 3.5) * 5.2; L = 62 - abs(i - 3.5) * 4
        arms += f'<path class="w{i % 3}" d="M-8 {y * .7:.1f}C-26 {y + bend * .3:.1f} -34 {y + bend * 1.5:.1f} {-L * .8:.0f} {y + bend:.1f}S{-L - 8:.0f} {y + bend * 1.7:.1f} {-L - 2:.0f} {y + bend * 2.1:.1f}"/>'
    return (f'<g fill="none" stroke="{c["fg"]}" stroke-width="5" stroke-linecap="round">{arms}</g><path fill="{c["fg"]}" d="M-16 -17C-6 -22 2 -30 20 -29C42 -28 54 -14 54 0S42 28 20 29C2 30 -6 22 -16 17C-20 8 -20 -8 -16 -17Z"/>'
            + ''.join(f'<circle cx="4" cy="{y}" r="6.6" fill="{c["bg"]}"/><circle cx="6" cy="{y}" r="3" fill="{c["fg"]}"/>' for y in (-14, 14)))

def draw(D, c):
    W, H, T = 1200, 384, 20; r = random.Random(5); first = D[0][0]; off = (first.weekday() + 1) % 7
    pos = [((i + off) // 7, (i + off) % 7) for i in range(len(D))]; cols = pos[-1][0] + 1; P = 1096 / cols; X, Y = 52 + P / 2, 158
    swim = .74                                                        # share of the loop spent crossing the page
    path = lambda u: (-90 + u * (W + 200), Y + 3 * P + math.sin(u * math.tau * 2.5) * 2.5 * P)
    cells, ink, seen = '', '', None
    for (d, lv, n), (cx, cy) in zip(D, pos):
        x, y = X + cx * P, Y + cy * P; cells += f'M{x:.1f} {y:.1f}h0'
        if cy == 0 or seen is None:
            if d.month != seen and cx < cols - 2: cells_label = d.strftime('%b').upper(); ink += text('mono', cells_label, x - P / 2, Y - 24, 17, c['dim']) if d.day <= 7 else ''; seen = d.month
        if not lv: continue
        u = (x + 55 + 90) / (W + 200); far = abs(path(u)[1] - y) / P; t = u * swim * T + .05 + far * .07 + r.random() * .1
        extra = ''.join(f'M{math.cos(a) * P * .62:.1f} {math.sin(a) * P * .62:.1f}h0' for a in (r.random() * math.tau for _ in range(lv - 2))) if lv > 2 else ''
        ink += f'<g transform="translate({x:.1f} {y:.1f})"><g class="i" style="animation-delay:{t:.2f}s"><path fill="{c["ink"][lv-1]}" d="{blot(r, P * (.37 + lv * .028))}"/>' + (f'<path stroke="{c["ink"][lv-1]}" stroke-width="3.6" stroke-linecap="round" d="{extra}"/>' if extra else '') + '</g></g>'
    keys = lambda dx=0: ''.join(f'{k / 24 * swim * 100:.2f}%{{transform:translate({path(k / 24)[0]:.0f}px,{path(k / 24)[1]:.0f}px) rotate({math.degrees(math.atan2(math.cos(k / 24 * math.tau * 2.5) * 2.5 * P * math.tau * 2.5, W + 200)) * .7:.0f}deg)}}' for k in range(25)) + f'100%{{transform:translate({W + 110}px,{path(1)[1]:.0f}px)}}'
    css = (f'@keyframes s{{{keys()}}}.s{{animation:s {T}s linear infinite}}'
           f'@keyframes i{{0%{{transform:scale(0);opacity:0}}.6%{{transform:scale(1.55);opacity:.75}}1.6%{{transform:scale(.9);opacity:1}}2.6%,84%{{transform:scale(1);opacity:1}}93%,100%{{transform:scale(1.5);opacity:0}}}}.i{{animation:i {T}s ease-out infinite backwards}}'
           '@keyframes w{50%{transform:rotate(9deg) scaleX(.86)}}.w0,.w1,.w2{animation:w 1.3s ease-in-out infinite}.w1{animation-delay:-.45s}.w2{animation-delay:-.9s}'
           '@keyframes q{0%{transform:translate(-30px,0) scale(.3);opacity:.75}100%{transform:translate(-120px,var(--y)) scale(1.5);opacity:0}}.q{animation:q 1.5s ease-out infinite}'
           '@media (prefers-reduced-motion:reduce){*{animation:none!important}.s{display:none}}')
    puff = ''.join(f'<circle class="q" style="--y:{r.uniform(-34, 34):.0f}px;animation-delay:{-k * .19:.2f}s" r="{r.uniform(6, 13):.1f}" fill="{c["ink"][1 + k % 3]}"/>' for k in range(8))
    total = sum(n for _, _, n in D); active = sum(1 for _, lv, _ in D if lv)
    body = text('mono', 'A YEAR IN INK', 52, 66, 17, c['dim'], track=2.2) + text('mono', 'PUBLIC CONTRIBUTIONS', W - 52, 66, 17, c['dim'], True, 2.2)
    body += f'<path stroke="{c["cell"]}" stroke-width="{P * .62:.1f}" stroke-linecap="round" d="{cells}"/>{ink}'
    body += text('disp', f'{total:,}', 50, 352, 40, c['fg']); w = sum(G['disp'][ch][0] * .4 for ch in f'{total:,}')
    body += text('serif', f'contributions on {active} days', 62 + w, 351, 30, c['a']) + f'<g class="s" transform="translate(-300 0)">{puff}{octopus(c)}</g>'
    t = f'{total:,} public contributions on {active} days in the last year, drawn as ink by a small octopus.'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{t}"><title>{t}</title><style>{css}</style><clipPath id="g"><rect x="2" y="2" width="{W-4}" height="{H-4}" rx="30"/></clipPath><g clip-path="url(#g)"><rect width="{W}" height="{H}" fill="{c["bg"]}"/>{body}</g><rect x="2" y="2" width="{W-4}" height="{H-4}" rx="30" fill="none" stroke="{c["fg"]}" stroke-width="3.5"/></svg>'

if __name__ == '__main__':
    D = days()
    for mode, c in (('light', PAPER), ('dark', INK)):
        s = draw(D, c); open(os.path.join(HERE, '..', 'assets', f'ink-{mode}.svg'), 'w').write(s); print(mode, len(s) // 1024, 'kB')
    print(D[0][0], D[-1][0], sum(d[2] for d in D), 'contributions')
