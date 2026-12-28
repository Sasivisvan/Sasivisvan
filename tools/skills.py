"""Draws the skills as glasses of ink. The fuller the glass, the more fluent.
Edit the percentages below, then run:  python3 tools/skills.py   (needs only Python)
Logos are from Simple Icons 13 (CC0)."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, 'glyphs.json'))); LOGO = json.load(open(os.path.join(HERE, 'logos.json')))
ROWS = [
    ('LANGUAGES', [('python', 'PYTHON', 90), ('javascript', 'JAVASCRIPT', 75), ('typescript', 'TYPESCRIPT', 70), ('cplusplus', 'C++', 65), ('openjdk', 'JAVA', 55), ('kotlin', 'KOTLIN', 45)]),
    ('FRAMEWORKS', [('fastapi', 'FASTAPI', 85), ('react', 'REACT', 72), ('nodedotjs', 'NODE.JS', 70), ('nextdotjs', 'NEXT.JS', 65), ('flutter', 'FLUTTER', 60), ('pytorch', 'PYTORCH', 50)]),
    ('DATA', [('mongodb', 'MONGODB', 72), ('sqlite', 'SQLITE', 70), ('mysql', 'MYSQL', 65), ('postgresql', 'POSTGRESQL', 62), ('supabase', 'SUPABASE', 50), ('redis', 'REDIS', 45)]),
    ('SHIPPING', [('githubactions', 'ACTIONS', 85), ('git', 'GIT', 82), ('vercel', 'VERCEL', 80), ('amazonwebservices', 'AWS', 65), ('linux', 'LINUX', 65), ('docker', 'DOCKER', 62)]),
]
PAPER, INK = dict(bg='#f2efe6', fg='#0d0d12', dim='#6b6962'), dict(bg='#0b0b0d', fg='#f2efe6', dim='#a3a099')
# '+' is not in glyphs.json, so it is drawn here, on the same 100-unit size.
EXTRA = {'+': [60, 'M26-56H34V-39H51V-31H34V-14H26V-31H9V-39H26Z']}

def text(face, t, x, y, size, col, anchor='start', track=0):
    g = lambda ch: G[face].get(ch) or EXTRA[ch]
    k = size / 100; w = sum(g(ch)[0] * k + track for ch in t) - track; x -= {'start': 0, 'middle': w / 2, 'end': w}[anchor]; d = ''
    for ch in t:
        adv, p = g(ch)
        if p: d += f'<path transform="translate({x:.1f} {y}) scale({k:.3f})" d="{p}"/>'
        x += adv * k + track
    return f'<g fill="{col}">{d}</g>'

R, P = 56, 112   # inside of the glass, and one wavelength
def wave(top, amp, x0):
    d = f'M{x0} {R+8}V{top:.1f}'
    for i in range(6): d += f'q{P/4} {-amp if i % 2 else amp} {P/2} 0'
    return d + f'V{R+8}Z'

def glass(i, cx, cy, logo, name, pct, c):
    top = R - 2 * R * pct / 100; t = 3.6 + i * 7 % 5 * .35; s = 56 / 24; delay = -(i * 1.37 % t)
    front, back, st = wave(top, 9, -R - P), wave(top - 2, -11, -R - P), f'style="animation-duration:{t:.2f}s;animation-delay:{delay:.2f}s"'
    mark = lambda col, clip='': f'<g{clip}><path fill="{col}" transform="translate(-28 -28) scale({s:.4f})" d="{LOGO[logo]}"/></g>'
    b = f'<clipPath id="w{i}"><path class="w" {st} d="{front}"/></clipPath>'
    b += f'<g clip-path="url(#g)"><path class="v" {st} fill="{c["fg"]}" opacity=".28" d="{back}"/><path class="w" {st} fill="{c["fg"]}" d="{front}"/></g>'
    b += mark(c['fg']) + mark(c['bg'], f' clip-path="url(#w{i})"')
    for k, x in enumerate((-37, 38)):   # bubbles, only as high as the ink
        b += f'<circle class="u" style="--h:{-(R - 22 - top):.0f}px;animation-delay:{-(i * .9 + k * 2.1) % 5 - 5:.1f}s" cx="{x}" cy="26" r="{2.6 + k}" fill="none" stroke="{c["bg"]}" stroke-width="1.6"/>'
    b += f'<circle r="62" fill="none" stroke="{c["fg"]}" stroke-width="3"/><path d="M-49-19A52 52 0 0 1-30-43" fill="none" stroke="{c["fg"]}" stroke-width="3" stroke-linecap="round" opacity=".55"/>'
    return f'<g transform="translate({cx} {cy})">{b}</g>' + text('mono', name, cx, cy + 92, 19, c['fg'], 'middle', .4)

def draw(c):
    w, h = 1200, 936; b, n = '', 0
    b += text('disp', 'SKILLS', 50, 112, 84, c['fg']) + text('serif', 'The fuller the glass, the more fluent I am.', 1148, 106, 34, c['fg'], 'end')
    for r, (label, items) in enumerate(ROWS):
        cy = 220 + r * 192; b += text('mono', label, 52, cy + 6, 18, c['dim'], track=1.6)
        for j, it in enumerate(items): b += glass(n, 282 + j * 161, cy, *it, c); n += 1
    css = (f'@keyframes w{{to{{transform:translateX({P}px)}}}}.w,.v{{animation:w 4s linear infinite}}.v{{animation-direction:reverse}}'
           '@keyframes u{0%{transform:translateY(0);opacity:0}15%{opacity:.8}85%{opacity:.8}100%{transform:translateY(var(--h));opacity:0}}.u{opacity:0;animation:u 5s ease-in infinite}'
           '@media (prefers-reduced-motion:reduce){*{animation:none!important}}')
    title = 'Skills. ' + ' '.join(f'{l.capitalize()}: ' + ', '.join(x[1] for x in it) + '.' for l, it in ROWS)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title}"><title>{title}</title><style>{css}</style>'
            f'<clipPath id="g"><circle r="{R}"/></clipPath><rect x="2" y="2" width="{w-4}" height="{h-4}" rx="30" fill="{c["bg"]}" stroke="{c["fg"]}" stroke-width="3.5"/>{b}</svg>')

for mode, c in (('light', PAPER), ('dark', INK)):
    s = draw(c); open(os.path.join(HERE, '..', 'assets', f'skills-{mode}.svg'), 'w').write(s); print(mode, len(s) // 1024, 'kB')
