"""The shared banner: hills whose outlines are MTR strands.
Each line is one calendar year. Its shape is the spread of ages at death at that year's US death rates
(R package survival, table survexp.us). Left to right is age: methylation in youth, proteins in midlife, neurons in later life."""
import math, re, os
import numpy as np
from mtr_draw import *
HERE = os.path.dirname(os.path.abspath(__file__))
_a = np.load(os.path.join(HERE, 'lifespan_us_1940_2020.npy')).reshape(110, 2, 81, order='F')*365.25
def spread(year):
    d = 0
    for s in (0, 1):
        S = np.exp(-np.concatenate([[0], np.cumsum(_a[:, s, year-1940])])); d = d+(S[:-1]-S[1:])/2
    d[0:2] = d[2]
    for _ in range(3): d = np.convolve(np.pad(d, 2, 'edge'), [.1, .2, .4, .2, .1], 'valid')
    return d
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
def hills(W=340, H=330, n=17, top=112, gap=12.4, amp=78, ink=MAROON, bg=PALE, sun='#ffffff', sunat=(.2, .2, 27), first=1940, last=2020, k=2, ages=(5, 105), cuts=(37, 63), steep=.62, body=False):
    names = ['tau', 'gfap', 'synuclein', 'tdp43', 'nfl', 's100b']; o = [f'<rect width="{W}" height="{H}" fill="{bg}"/>', f'<circle cx="{f(W*sunat[0])}" cy="{f(H*sunat[1])}" r="{sunat[2]}" fill="{sun}"/>']
    xs = np.linspace(-6, W+6, 260); A = lambda x: ages[0]+x/W*(ages[1]-ages[0]); inv = lambda a: (a-ages[0])/(ages[1]-ages[0])*W
    for j in range(n):
        d = spread(round(first+(last-first)*j/(n-1))); base = top+j*gap
        Y = lambda x, d=d, base=base: base-amp*float(np.interp(A(x), np.arange(110)+.5, d))/.0365
        pts = 'L'.join(f(x)+' '+f(Y(x)) for x in xs); o.append(f'<path d="M{pts}L{W+6} {H+6}L-6 {H+6}z" fill="{bg}"/>')
        a, b = inv(cuts[0])+(j*23 % 17)-8, inv(cuts[1])+(j*31 % 19)-9; p = Bent(ink, bg, Y, 0)
        p.line(-6, 0, a, 0, .95); x = 5+(j*13 % 11); i = 0
        while x < a-5:                                    # methylation: sites drift from full to half with age
            q = ((i*37+j*19) % 11)/11-.5; u = min(1, max(0, (x/a*.5+q*.35)*1.1)); p.site(x, 0, 1-u if i % 2 else u, 2.05); x += (6.2 if i % 2 == 0 else 15)+(i*29+j*7) % 7*.75; i += 1
        o.append(p.finish()); X = (b-a)/2; p = Bent(ink, bg, Y, a+X); protein(p, names[j % 6], X, 0); o.append(p.finish())
        X = (W+8-b)/2; p = Bent(ink, bg, Y, b+X); ok = lambda v: -1.05 < (Y(b+X+v+2)-Y(b+X+v-2))/4 < steep*.8
        row = cells(j, X, ok)
        if row: neurons(p, [(0, X, 1, row)])
        else: p.line(-X, 0, X, 0, .85); myelin(p, -X, 0, 1, 3, 2*X-2)
        o.append(p.finish())
#; o.append(p.finish())
    g = f'<g fill="none" stroke="{ink}" stroke-linecap="round" stroke-linejoin="round">'+''.join(o).replace('<rect ', '<rect stroke="none" ').replace(f'fill="{sun}"/>', f'fill="{sun}" stroke="none"/>', 1).replace(f'z" fill="{bg}"/>', f'z" fill="{bg}" stroke="none"/>')+'</g>'
    return g if body else svg(g, 0, 0, W, H, k)
if __name__ == '__main__':
    os.makedirs('out', exist_ok=True); w = lambda n, s: (open(f'out/{n}.svg', 'w').write(s), print(n, len(s)))
    w('hills_pink', hills()); w('hills_maroon', hills(ink=PALE, bg=MAROON, sun=GOLD)); w('hills_white', hills(ink=MAROON, bg='#ffffff', sun=PALE))
    w('banner_maroon', hills(640, 200, 9, 92, 12.6, 66, PALE, MAROON, GOLD, (.13, .25, 22))); w('banner_pink', hills(640, 200, 9, 92, 12.6, 66, MAROON, PALE, '#ffffff', (.13, .25, 22)))
    for k in ['methylation', 'neuron', 'cortex', 'cerebellum', *PROTEIN]: w('strand_'+k, strand(k)); w('strand_'+k+'_on-maroon', strand(k, PALE, MAROON))
