"""Three minimal brains (young, older, dementia) as SVG, seen as coronal slices. Needs numpy and shapely.
Usage: python3 brains.py <output folder>. One model draws all three; only the numbers in STAGES change.
Five things tell the story: folds open, cortex thins, ventricles grow, hippocampus shrinks, white matter damage appears."""
import os, sys
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity as af
# scale: brain inside a fixed skull. puff: size of the folds. w: gap between folds. t: cortex. v: ventricles. hip, pocket: hippocampus and the fluid round it
STAGES = {
 'young':    dict(scale=1,   puff=1,   w=2.4, t=6.2, v=0,   hip=1,   pocket=0,   spots=[]),
 'older':    dict(scale=.95, puff=.97, w=4.2, t=4.9,   v=.42, hip=.8,  pocket=.45, spots=[(37,27.5,2.7)]),
 'dementia': dict(scale=.88, puff=.93, w=6.6, t=3.4, v=1,   hip=.52, pocket=1,   spots=[(16,13.5,2.7),(43,25,4.2),(55,48.5,3),(47,77,3)])}
LABEL = {'young':'Healthy young adult','older':'Older adult','dementia':'Dementia'}
FOLDS = [(15.5,18.5,18),(42,27,18),(52,49,16.5),(49,76,17.5),(28,86,15.5)]     # right side: x, y, radius
GAPS = [[(35.5,1),(32.2,11.9),(30,17)], [(68,31),(58.8,33.8),(50,38)], [(78,65),(60.6,63),(47,60.5)], [(48.5,101),(44.9,91.6),(41.5,87)]]
CORE = [(0,14),(22,18),(44,34),(47,50),(45,72),(34,84),(24,76),(12,72),(0,72)]
lerp = lambda a, b, u: a+(b-a)*u
def spline(P, closed=True, n=16):
    P = np.array(P, float); N = len(P); out = []
    for i in range(N if closed else N-1):
        g = lambda k: P[k % N] if closed else P[min(max(k, 0), N-1)]
        a, b, c, d = g(i-1), g(i), g(i+1), g(i+2)
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not closed: out.append(P[-1])
    return np.array(out)
mir = lambda g: unary_union([g, af.scale(g, -1, 1, origin=(0, 0))])
soft = lambda g, r: g.buffer(-r, 24).buffer(2*r, 24).buffer(-r, 24)
def shapes(name):
    s = STAGES[name]; k, v = s['scale'], s['v']; at = lambda x, y: (x*k, 54+(y-54)*k)
    folds = unary_union([Point(at(x, y)).buffer(r*s['puff']*k, 32) for x, y, r in FOLDS]+[Polygon([at(*p) for p in CORE])])
    gaps = [LineString(spline([at(*p) for p in q], False)).buffer(s['w']/2, 24) for q in GAPS]
    right = folds.intersection(box(0, -9, 99, 130)).difference(unary_union(gaps))
    right = right.buffer(-3, 24).buffer(3, 24).union(right.intersection(box(0, -9, 8, 130))); right = max(getattr(right, 'geoms', [right]), key=lambda g: g.area)
    stem = Polygon(spline([(0,60),(13,62),(10.5,76),(12,90),(9,100),(0,102.5),(-9,100),(-12,90),(-10.5,76),(-13,62)])); stem = af.scale(stem, .55+.45*k, .55+.45*k, origin=(0, 60))
    mid = unary_union([box(-14, at(0, 25)[1]+3, 14, 72), box(-17.5*k, 55, 17.5*k, at(0, 77)[1])]); brain = unary_union([mir(right), mid]).difference(LineString([(0, -20), at(0, 24)]).buffer(s['w']/2, 24)); brain = brain.buffer(-2.4, 24).buffer(2.4, 24)
    white = unary_union([brain.buffer(-s['t'], 24).buffer(-1.6, 24).buffer(1.6, 24), box(-14, at(0, 25)[1]+s['w']/2+s['t'], 14, 70), box(-17.5*k, 55, 17.5*k, at(0, 77)[1]), mir(box(0, 55, 27*k, 76.5)).intersection(brain), stem]); white = white.buffer(1.5, 24).buffer(-1.5, 24)
    # two wings, like a butterfly
    L = lambda a, b: (lerp(a[0], b[0], v), lerp(a[1], b[1], v))
    wing = Polygon(spline([L((1.6,42),(1.8,36)), L((7,39.5),(13.5,31.5)), L((13.4,37.2),(25,28.8)), L((14.4,40.6),(32,38.5)), L((8.4,45.6),(20,52)), L((3,50.5),(5,63)), L((1.5,48.5),(1.8,58))])).buffer(-lerp(1.4, 3.6, v), 24).buffer(lerp(1.9, 4, v), 24)
    h, q = s['hip'], s['pocket']; hx, hy = at(28.5, 78)
    bean = LineString(spline([(hx-6*h, hy+1.5*h), (hx-1.5*h, hy-2.4*h), (hx+4.6*h, hy-1.2*h), (hx+4.4*h, hy+3*h)], False)).buffer(3.3*h, 24)
    pocket = unary_union([bean.buffer(1.1+.6*q, 24), Point(hx+1.5*q, hy-2.5*q).buffer(9.6*q, 32)]) if q else bean.buffer(.01)
    pocket = pocket.buffer(3, 24).buffer(-3, 24)
    spots = [Point(at(x, y)).buffer(r, 24) for x, y, r in s['spots']]
    return dict(stem=stem, brain=brain, white=white, wing=mir(wing), pocket=mir(pocket) if q else None, bean=mir(bean), spots=mir(unary_union(spots)) if spots else None)
S = {k: shapes(k) for k in STAGES}
SKULL = mir(Polygon(spline([(-18,-3.4),(0,-3.2),(18,-3.4),(41,3),(59,17.5),(69,41),(70,63),(65,86),(50,101.5),(28,106),(10,107.4),(0,107.6),(-10,107.4)], False)).buffer(0).intersection(box(0, -9, 90, 130))).buffer(.01)
n2 = lambda v: ('%.2f' % v).rstrip('0').rstrip('.').replace('-0.', '-.') or '0'
def d(g, tol=.02):
    o = ''
    for p in getattr(g, 'geoms', [g]):
        for r in (p.exterior, *p.interiors): o += 'M'+'L'.join(f'{n2(x)} {n2(y)}' for x, y in list(r.simplify(tol).coords)[:-1])+'z'
    return o
MAROON, GOLD, SOFT, PALE = '#7a0019', '#c5a14e', '#b0616f', '#dcb9bf'
COLORS = {
 'light':     dict(csf=MAROON,    cortex='#cf8f9b', white='#f9ecee', deep=SOFT,      skull=MAROON,    hurt=GOLD),
 'dark':      dict(csf='#1c0d11', cortex='#c07c89', white='#f3dfe2', deep='#9c4f5d', skull='#dcb9bf', hurt='#c99a35'),
 'on-maroon': dict(csf=MAROON,    cortex='#d3a0a9', white='#fbf1f2', deep=SOFT,      skull=PALE,      hurt=GOLD),
 'on-pink':   dict(csf=MAROON,    cortex=SOFT,      white='#ffffff', deep='#8f3a4a', skull=MAROON,    hurt=GOLD),
 'gold':      dict(csf=MAROON,    cortex=GOLD,      white='#f5eddb', deep='#a37f2c', skull=GOLD,      hurt=SOFT),
 'line':      dict(csf='#ffffff', cortex='#ffffff', white='#ffffff', deep='#ffffff', skull=MAROON,    hurt=GOLD, ink=MAROON)}
def brain(name, c):
    s = S[name]; st = f' stroke="{c["ink"]}" stroke-width="1.3" stroke-linejoin="round"' if 'ink' in c else ''
    o = f'<path d="{d(SKULL)}" fill="{c["csf"]}" stroke="{c["skull"]}" stroke-width="1.5"/>'
    for k, col in (('brain','cortex'),('white','white'),('spots','hurt'),('wing','csf'),('pocket','csf'),('bean','deep')):
        if s[k] is not None: o += f'<path d="{d(s[k])}" fill="{c[col]}" fill-rule="evenodd"{"" if k == "spots" else st}/>'
    return o
BW, BH = 144, 116
def svg(body, w, h, title, k=3): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n2(w)} {n2(h)}" width="{n2(w*k)}" height="{n2(h*k)}" role="img"><title>{title}</title>{body}</svg>'
def panel(c, gap=16): return svg(''.join(f'<g transform="translate({BW/2+i*(BW+gap)} 6)">{brain(k, c)}</g>' for i, k in enumerate(STAGES)), 3*BW+2*gap, BH, 'Three brains: healthy young adult, older adult and dementia')
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'; os.makedirs(out, exist_ok=True); W = lambda n, s: open(os.path.join(out, n+'.svg'), 'w').write(s)
    for v, c in COLORS.items():
        x = '' if v == 'light' else '_'+v; W('brains_panel'+x, panel(c))
        for k in STAGES: W(f'brain_{k}{x}', svg(f'<g transform="translate({BW/2} 6)">{brain(k, c)}</g>', BW, BH, LABEL[k]+' brain'))
