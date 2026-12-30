"""The home page picture: hills whose outlines are strands.
Each line is one birth year, and its height is the rate of new dementia diagnoses at each age (see dementia.py).
Left to right is age: DNA first, then methylation, proteins, neurons and cognitive testing. The details along a line are decoration."""
import math, os, re
import numpy as np
from mtr_draw import *
from dementia import rate
from ends import dna, testing, end_strand
class Bent(Pen):
    """A Pen whose straight rows follow a curve. x0 shifts the row, Y is the curve."""
    def __init__(s, c, bg, Y, x0): super().__init__(c, bg); s.Y, s.x0 = Y, x0
    def at(s, x, y):
        X = x+s.x0; sl = (s.Y(X+.5)-s.Y(X-.5)); L = math.hypot(1, sl)
        return X-y*sl/L, s.Y(X)+y/L, math.degrees(math.atan(sl))
    def pt(s, x, y): a = s.at(x, y); return f(a[0])+' '+f(a[1])
    def run(s, x0, x1, y): n = max(1, int(abs(x1-x0)/3)); return 'M'+'L'.join(s.pt(x0+(x1-x0)*i/n, y) for i in range(n+1))
    def path(s, d, w=.95):
        super().path(re.sub(r'(-?[\d.]+)[ ](-?[\d.]+)', lambda m: s.pt(float(m[1]), float(m[2])), d), w)
    def line(s, x0, y0, x1, y1, w=.95):
        if y0 == y1: Pen.path(s, s.run(x0, x1, y0), w)
        else: Pen.path(s, f'M{s.pt(x0, y0)}L{s.pt(x1, y1)}', w)
    def dot(s, x, y, r): a = s.at(x, y); super().dot(a[0], a[1], r)
    def hole(s, x, y, r): a = s.at(x, y); super().hole(a[0], a[1], r)
    def pill(s, x0, x1, y, h, open_=False):
        d = s.run(x0+h/2, max(x0+h/2+.1, x1-h/2), y); Pen.path(s, d, h)
        if open_: s.o.append(f'<path d="{d}" stroke="{s.bg}" stroke-width="{f(h-1.7)}"/>')
    def finish(s):
        def cell(m): X, Y, a = s.at(float(m[1]), float(m[2])); return f'transform="translate({f(X)} {f(Y)}) rotate({f(a)}) scale({m[3]})"'
        return ''.join(re.sub(r'transform="translate\((\S+) (\S+)\) scale\(([^)]*)\)"', cell, o) for o in s.o)
def cells(j, X, ok=lambda v: True):
    A = [('P',0),('C',36),('S',48.6),('P',66),('B',108),('S',122)]; K = [('G',0),('K',19.5),('G',53.6),('K',73.1),('G',107.2),('K',126.7)]
    base = K if j % 4 == 2 else A; period = 160.8 if j % 4 == 2 else 143; off = -X+16-(j*37 % 60); out = []
    for r in range(-1, int(2*X/period)+3):
        for k, x in base:
            v = off+r*period+x
            if -X+14 < v < X-13 and ok(v): out.append((k, v))
    out = [c for i, c in enumerate(out) if c[0] not in 'CBG' or (i+1 < len(out) and out[i+1][0] == ('K' if c[0] == 'G' else 'S') and out[i+1][1]-c[1] < 25)]
    while out and out[0][0] in 'SB': out.pop(0)
    while out and out[-1][0] in 'CBG': out.pop()
    return out
STAGES = ('young', 'midlife', 'older', 'dementia')
def slices(kind, x, y, w):
    """Four coronal brain slices in a row (made by slices.py). The wider gap marks dementia as a disease, not the last age."""
    o = ''
    for i, n in enumerate(STAGES):
        t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'slices', f'brain_{n}_{kind}.svg')).read(); t = re.sub(r'<title>.*?</title>|<metadata.*?</metadata>', '', t, flags=re.S)
        t = re.sub(r'(?<=[\d.])(\d*\.\d)\d+|(\.\d)\d+', lambda m: m[1] or m[2], t[t.index('>')+1:t.rindex('</svg>')])
        o += f'<svg x="{f(x+i*w*1.06+(w*.12 if i == 3 else 0))}" y="{y}" width="{w}" height="{f(w*116/142)}" viewBox="0 0 142 116" stroke="none">{t}</svg>'
    return o
def hills(W=340, H=330, n=14, top=167, gap=11, lift=15.5, ink=MAROON, bg=PALE, sun='#ffffff', sunat=(.2, .19, 27), born=(1902, 1941), brains=None, ages=(40, 95), cuts=(47.5, 57, 68, 82), k=2):
    """n lines, from the oldest birth year at the back to the youngest at the front. lift = height of 1 new case per 100 people a year.
    The study had not yet followed people born from 1932 past 85, so their lines end in dots there."""
    # brains = (color ending, x, y, width of one) puts the slices in place of the sun
    names = ['tau', 'gfap', 'synuclein', 'tdp43', 'nfl', 's100b']; o = [f'<rect width="{W}" height="{H}" fill="{bg}"/>', slices(*brains) if brains else f'<circle cx="{f(W*sunat[0])}" cy="{f(H*sunat[1])}" r="{sunat[2]}" fill="{sun}" stroke="none"/>']
    xs = np.linspace(-6, W+6, 260); A = lambda x: ages[0]+x/W*(ages[1]-ages[0]); inv = lambda a: (a-ages[0])/(ages[1]-ages[0])*W
    for j in range(n):
        year = born[0]+(born[1]-born[0])*j/(n-1); base = top+j*gap; Y = lambda x, year=year, base=base: base-lift*float(rate(A(x), year))
        pts = 'L'.join(f(x)+' '+f(Y(x)) for x in xs); o.append(f'<path d="M{pts}L{W+6} {H+6}L-6 {H+6}z" fill="{bg}"/>')
        z, a, b, e = (inv(c)+(j*m % 13)-6 for c, m in zip(cuts, (17, 23, 31, 29))); end = W-1
        if year >= 1932: end = inv(85); e = end-(38 if j % 2 else 44)*W/340
        p = Bent(ink, bg, Y, 0); dna(p, -10+(j*7 % 5), z); p.line(z, 0, a, 0, .95); x = z+6; i = 0
        while x < a-5:                                    # methylation: sites drift from full to half with age
            q = ((i*37+j*19) % 11)/11-.5; u = min(1, max(0, ((x-z)/(a-z)*.5+q*.35)*1.1)); p.site(x, 0, 1-u if i % 2 else u, 2.05); x += (6.2 if i % 2 == 0 else 15)+(i*29+j*7) % 7*.75; i += 1
        o.append(p.finish()); X = (b-a)/2; p = Bent(ink, bg, Y, a+X); protein(p, names[j % 6], X, 0); o.append(p.finish())
        X = (e-b)/2; p = Bent(ink, bg, Y, b+X); row = cells(j, X)
        if row: neurons(p, [(0, X, 1, row)])
        else: p.line(-X, 0, X, 0, .85); myelin(p, -X, 0, 1, 3, 2*X-2)
        o.append(p.finish()); p = Bent(ink, bg, Y, 0); testing(p, e, end, 0, j*2); x = end+3.5
        if year < 1932: p.line(end, 0, W+6, 0); x = W
        while x < W: p.dot(x, 0, .75); x += 3.6
        o.append(p.finish())
    return svg(f'<g fill="none" stroke="{ink}" stroke-linecap="round" stroke-linejoin="round">'+''.join(o).replace('<rect ', '<rect stroke="none" ').replace(f'z" fill="{bg}"/>', f'z" fill="{bg}" stroke="none"/>')+'</g>', 0, 0, W, H, k)
