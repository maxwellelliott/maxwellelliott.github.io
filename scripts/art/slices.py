"""Four coronal brain slices (young, midlife, older, dementia) as SVG, all cut at the same level: the body of the
hippocampus and the front of the pons. Needs numpy and shapely. Usage: python3 brains.py <output folder>
One model draws all four. Only the numbers in STAGES change, so any difference between two brains is deliberate."""
import math, os, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity as af
# scale: brain inside a fixed skull. temporal: extra shrinkage of the temporal lobe. t: cortex. w: sulcus width.
# v: ventricles, 0 to 1. third: half width of third ventricle. horn, hip: temporal horn and hippocampus. cc: callosum. deep: deep gray.
STAGES = {
 'young':    dict(scale=1,    temporal=1,   t=4.5, w=.9,  v=0,   third=.7,  horn=0,   hip=1,   cc=6.2, deep=1,   wmh=0),
 'midlife':  dict(scale=.988, temporal=.99, t=4.1, w=1.5, v=.13, third=1.0, horn=.1,  hip=.96, cc=6.0, deep=.97, wmh=1),
 'older':    dict(scale=.966, temporal=.97, t=3.6, w=2.6, v=.43, third=1.9, horn=.35, hip=.82, cc=5.0, deep=.9,  wmh=2),
 'dementia': dict(scale=.93,  temporal=.9,  t=2.7, w=3.9, v=1,   third=3.6, horn=1,   hip=.52, cc=3.2, deep=.8,  wmh=3)}
LABEL = {'young':'Healthy young adult','midlife':'Midlife','older':'Older adult','dementia':'Dementia'}
HULL = [(0,3),(6,.6),(16,0),(32,4),(48,14),(60,30),(66,47),(67.5,62),(65,78),(57,92),(44,100),(31,101.5),(21,98),(15.8,90),(16,82),(20,76.5),(15,71),(8,69),(0,69)]
SULCI = [[(22,-7),(25.5,4),(24.5,12)], [(50,4),(41,12),(39.5,22)], [(74,30),(61,29),(52,33.5)],            # frontal and parietal
         [(77,60),(63,55.5),(51,55.5),(44.6,52)], [(45.4,46),(44.4,52),(43.4,61)],                          # Sylvian fissure and insula
         [(77,71),(65,73),(54,69.5)], [(64,104),(55,94),(50.5,84)], [(39,112),(41,102),(39.5,94)],       # temporal
         [(-3,14),(4,13.2),(9.5,15.8)]]                                                                      # cingulate
lerp = lambda a, b, u: a+(b-a)*u
def spline(P, closed=True, n=10):
    P = np.array(P, float); N = len(P); out = []
    for i in range(N if closed else N-1):
        g = lambda k: P[k % N] if closed else P[min(max(k, 0), N-1)]
        a, b, c, d = g(i-1), g(i), g(i+1), g(i+2)
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not closed: out.append(P[-1])
    return np.array(out)
def half(P): return Polygon(np.vstack([spline(P, False), [P[0]]])).buffer(0)
def mir(g): return unary_union([g, af.scale(g, -1, 1, origin=(0, 0))])
def cut(P, w0, w1):                                       # a sulcus, wider at the mouth
    q = spline(P, False, 14); return unary_union([Point(p).buffer(lerp(w0, w1, i/len(q))/2, 8) for i, p in enumerate(q)]+[LineString(q).buffer(min(w0, w1)/2, 8)])
def ell(x, y, rx, ry, a=0): return af.rotate(af.scale(Point(x, y).buffer(1, 24), rx, ry), a)
def shapes(name):
    s = STAGES[name]; v, w = s['v'], s['w']; R = 4.6 if w < 3 else 3.6      # how round the gyri are
    def mv(P):
        o = []
        for x, y in P:
            if y > 64 and x > 14.5: x, y = 34+(x-34)*s['temporal'], 80+(y-80)*s['temporal']
            o.append((x*s['scale'], 55+(y-55)*s['scale']))
        return o
    pial = half(mv(HULL)).difference(unary_union([cut(mv(c), w*1.5, w*.95) for c in SULCI]+[box(-1, -9, .45+w*.32, 26.5)]))
    pial = pial.buffer(-R, 16).buffer(R, 16); pial = max(getattr(pial, 'geoms', [pial]), key=lambda g: g.area)
    white = pial.buffer(-s['t'], 12); white = white.buffer(-1, 12).buffer(1, 12).intersection(box(0, -9, 90, 120))
    # corpus callosum, and the deep core where there is no cortex
    top = 27.5+(6.2-s['cc'])*.25-1.5*v; cc = s['cc']
    call = half([(0,top),(9,top-.3),(18,top-3),(26,top-6),(33,top-1),(26,top+cc+1),(13,top+cc+.6),(0,top+cc)])
    core = half(mv([(0,min(32, top+2)),(14,30),(28,30),(37.5,40),(38.5,52),(37.5,63),(30,68.5),(22,69.8),(14,69),(7,68),(0,68)]))
    base = box(-1, 60, 27.5*s['scale'], 77).intersection(pial); pial = unary_union([pial, call, core]); white = unary_union([white, call, core, base]); white = white.buffer(1.2, 8).buffer(-1.2, 8).intersection(pial)
    # ventricles
    r = top+cc; V = lambda a, b: (lerp(a[0], b[0], v), r+lerp(a[1], b[1], v))
    lat = half([V((.9,.5),(.8,.6)), V((6,.7),(9,.2)), V((10.5,-.5),(19,-3.4)), V((13.2,.1),(25,-3)), V((11.2,2.2),(25.4,4.2)), V((7,3.6),(19,11.5)), V((3.5,4.6),(9,15.2)), V((.9,4.8),(.9,16.2))]).buffer(.35, 8)
    d = s['deep']; floor = r+lerp(4.8, 16.2, v); tw = s['third']
    third = half([(0,floor+1.6),(tw*.8,floor+2),(tw,55),(tw*1.05,60),(tw*.6,65.5),(0,66)])
    tt = floor+lerp(-1.2, -3.4, v); tb = 64.5-(1-d)*6; thal = half([(tw+1.1,tt+3),(8+tw*.6,tt+.5),(16*d+tw,tt+4.5),(17.5*d+tw,(tt+tb)/2+1),(11*d+tw,tb),(tw+1.4,tb-2.5)]).difference(lat.buffer(1.1, 8))
    cx, cy = lerp(15.2, 28, v), r+lerp(2.6, 2.6, v); caud = ell(cx, cy, 2.5*d*d, 4.4*d, lerp(-38, -4, v)).difference(lat.buffer(.55, 8))
    dx = lerp(0, -1, v); put = half([(32+dx,43),(35.4+dx,46),(36.2+dx,54),(34.6+dx,61.5),(31.6+dx,63.5),(29.6+dx,58),(29.2+dx,48)]).buffer(-1.5, 12).buffer(1.5, 12); put = af.scale(put, d, d).intersection(white.buffer(-1.1))
    pal = af.scale(half([(27.6+dx,48.5),(28.2+dx,56),(28.6+dx,61.5),(24.5+dx,59),(21.8+dx,55.5)]).buffer(-.9, 12).buffer(.9, 12), d, d)
    # hippocampus, temporal horn and choroid fissure
    h, q = s['hip'], s['horn']; hx, hy = mv([(26, 83)])[0]; hx -= 1.4*q; hy += 3.2*q
    hip = unary_union([ell(hx, hy, 7.2*h**.6, 4.7*h, 8), ell(hx-6*h**.6, hy+1.3*h, 3.2*h**.5, 2.9*h, 0)]).buffer(1, 8).buffer(-1, 8)
    horn = unary_union([ell(hx+7.6*h**.6+.8+1.6*q, hy-.2-1.2*q, 1+3.6*q, 2.8+4*q, -18), cut([(hx+7*h**.6+q, hy-3-2*q),(hx, hy-5.4*h-.4-1.2*q),(hx-7, hy-5.2-.5*q),(hx-11.5+2.5*q, hy-4.6)], .9+3.4*q, 1+1.6*q)])
    horn = horn.union(hip.buffer(.5+.2*q, 10)).buffer(2.4, 12).buffer(-2.4-1.6*q, 12).buffer(1.6*q, 12)
    horn = horn.difference(cut(mv(SULCI[6]), w, w).buffer(s['t']+1.6)).buffer(-.6, 8).buffer(.6, 8).union(hip.buffer(.5))
    curl = spline([(hx+3.9*h**.6, hy+.9*h), (hx+4.3*h**.6, hy-1.5*h), (hx, hy-2.3*h), (hx-4*h**.6, hy-.9*h), (hx-2*h**.6, hy+.9*h), (hx+.8*h**.6, hy+.5*h)], False, 6)
    # white matter damage
    W = []; k = s['wmh']; tipx, tipy = V((13.2,.1),(25,-3)); rnd = lambda c, r: Point(c).buffer(r, 12)
    if k == 1: W = [ell(tipx+1.2, tipy-1.2, 1.8, 1.3, -40)]
    if k >= 2:
        W = [ell(tipx+1.5, tipy-1.8, 2.6+1.7*(k-2), 3.6+2.2*(k-2), 58), lat.buffer(.9+1.1*(k-2), 10).intersection(box(8+2*k, -9, 90, tipy+.2+1.2*k))]
        W += [ell(*mv([c])[0], a*(1+.25*(k-2)), b*(1+.25*(k-2)), g) for c, a, b, g in ([((31.5,17.5),1.4,2,20)] if k == 2 else [])+[((47,24.5),2,1.3,-30)]+([((13,8.5),1.2,1.8,0),((55,43.5),2.2,1.3,10)] if k == 3 else [])]
    if W: W = unary_union(W).buffer(.6, 8).buffer(-.6, 8).intersection(white.buffer(-.7)); W = unary_union([W.buffer(-1.7, 12).buffer(1.7, 12)]+[p for p in getattr(W, 'geoms', [W]) if 1.5 < p.area < 22]).difference(unary_union([lat, caud.buffer(.5), put.buffer(.6), thal.buffer(.6), horn]))
    stem = half([(0,60),(16,64),(14,70),(10.6,76),(13,82.5),(13.8,90),(12,98),(7.5,103.5),(0,105)]); stem = af.scale(stem, .5+.5*s['scale'], .5+.5*s['scale'], origin=(0, 60))
    # fibres crossing the callosum
    fib = []
    for a, o in ((1, .3), (2, .7)):
        y0 = top+cc*o; e = mv([(31, 9) if a == 1 else (54, 19)])[0]; m = (15, y0-1.2) if a == 1 else (20, y0-2.4); m2 = (25, top-7) if a == 1 else (44, 30)
        g = LineString(spline([(0, y0), (7, y0-.1), m, m2, e], False, 12)).intersection(white.buffer(-1.2)); g = max(getattr(g, 'geoms', [g]), key=lambda z: z.length); fib.append(np.array(g.coords))
    tidy = lambda g: g.difference(horn).buffer(-.45, 8).buffer(.45, 8)
    rim = tidy(pial).difference(unary_union([base.buffer(.4)]))
    return dict(pial=mir(unary_union([p for p in getattr(rim, 'geoms', [rim]) if p.area > 6])), white=mir(tidy(white)).buffer(.1), stem=mir(stem).buffer(-5, 16).buffer(5, 16), lat=mir(lat), third=mir(third).buffer(-.45, 8).buffer(.45, 8), thal=mir(thal), caud=mir(caud), put=mir(put), pal=mir(pal), horn=mir(horn), hip=mir(hip), wmh=mir(W) if W else None, curl=curl, fib=fib)
S = {k: shapes(k) for k in STAGES}
SKULL = mir(half([(-17,-2),(0,-1.7),(17,-2),(34,2),(50.5,12),(62.5,28.5),(68.6,46),(69.6,63),(66.8,80.5),(58.5,94.5),(45.5,102.7),(31,104.6),(18,105.6),(8,107),(0,107.3),(-8,107)]).intersection(box(0, -9, 90, 120))).buffer(.01)
n2 = lambda v: ('%.2f' % v).rstrip('0').rstrip('.').replace('-0.', '-.') or '0'
def d(g, tol=.02):
    o = ''
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon' or p.area < .15: continue
        for r in (p.exterior, *p.interiors):
            c = list(r.simplify(tol).coords)[:-1]; o += 'M'+'L'.join(f'{n2(x)} {n2(y)}' for x, y in c)+'z'
    return o
line = lambda q, s=1: 'M'+'L'.join(f'{n2(s*x)} {n2(y)}' for x, y in q)
MAROON, GOLD, SOFT, PALE = '#7a0019', '#c5a14e', '#b0616f', '#dcb9bf'
# csf: fluid. cortex, white, deep: tissue. line: skull. hurt: white matter damage. bg None = transparent
COLORS = {
 'light':     dict(csf=MAROON,    cortex='#c98592', white='#f9ecee', deep=SOFT,      skull=MAROON,    hurt=GOLD, text='#2e2023'),
 'dark':      dict(csf='#1c0d11', cortex='#c07c89', white='#f3dfe2', deep='#9c4f5d', skull='#dcb9bf', hurt='#c99a35', text='#f4eaec'),
 'on-maroon': dict(csf=MAROON,    cortex='#d3a0a9', white='#fbf1f2', deep=SOFT,      skull=PALE,      hurt=GOLD, text='#ffffff'),
 'on-pink':   dict(csf=MAROON,    cortex=SOFT,      white='#ffffff', deep='#8f3a4a', skull=MAROON,    hurt=GOLD, text='#2e2023'),
 'gold':      dict(csf=MAROON,    cortex=GOLD,      white='#f5eddb', deep='#a37f2c', skull=GOLD,      hurt='#b0616f', text='#ffffff'),
 'line':      dict(csf='#ffffff', cortex='#ffffff', white='#ffffff', deep='#ffffff', skull=MAROON,    hurt=GOLD, text='#2e2023', ink=MAROON)}
def brain(name, c):
    s = S[name]; ink = c.get('ink'); st = f' stroke="{ink}" stroke-width=".8"' if ink else ''
    P = lambda g, col: f'<path d="{d(g)}" fill="{col}" fill-rule="evenodd"{st}/>'
    o = f'<path d="{d(SKULL)}" fill="{c["csf"]}" stroke="{c["skull"]}" stroke-width="1.1"/>'
    o += P(s['stem'], c['white'])+P(s['pial'], c['cortex'])+P(s['white'], c['white'])
    if not ink:
        for q in s['fib']:
            for m in (1, -1): o += f'<path d="{line(q, m)}" fill="none" stroke="{c["cortex"]}" stroke-width=".85" stroke-linecap="round" stroke-dasharray="4.2 {n2({"young":1.6,"midlife":1.8,"older":3,"dementia":5.5}[name])}" stroke-dashoffset="2.1"/>'
    for k in ('put', 'pal', 'thal', 'caud'): o += P(s[k], c['deep'] if k != 'pal' or ink else c['cortex'])
    if s['wmh'] is not None: o += f'<path d="{d(s["wmh"])}" fill="{c["hurt"]}" fill-rule="evenodd"/>'
    for k in ('lat', 'third', 'horn'): o += P(s[k], c['csf'])
    o += P(s['hip'], c['deep'])
    for m in (1, -1): o += f'<path d="{line(s["curl"], m)}" fill="none" stroke="{ink or c["white"]}" stroke-width=".75" stroke-linecap="round" stroke-linejoin="round"/>'
    return o
BW, BH = 142, 116
def svg(body, w, h, k=3, title=''): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n2(w)} {n2(h)}" width="{n2(w*k)}" height="{n2(h*k)}" role="img"><title>{title}</title>{body}</svg>'
def single(name, c): return svg(f'<g transform="translate({BW/2} 5)">{brain(name, c)}</g>', BW, BH, 3, LABEL[name]+' brain, coronal slice')
def panel(c, cols=4, gap=12):
    rows = 4//cols; o = ''
    for i, k in enumerate(STAGES): o += f'<g transform="translate({BW/2+(i%cols)*(BW+gap)} {5+(i//cols)*(BH+gap)})">{brain(k, c)}</g>'
    return svg(o, cols*BW+(cols-1)*gap, rows*BH+(rows-1)*gap, 3, 'Four coronal brain slices: healthy young adult, midlife, older adult and dementia')
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'; os.makedirs(out, exist_ok=True); W = lambda n, s: open(os.path.join(out, n+'.svg'), 'w').write(s)
    for v, c in COLORS.items():
        sfx = '' if v == 'light' else '_'+v
        W('brains_panel'+sfx, panel(c)); W('brains_grid'+sfx, panel(c, 2))
        for k in STAGES: W(f'brain_{k}{sfx}', single(k, c))
