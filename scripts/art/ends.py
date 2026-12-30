"""The two ends of a line: a DNA double helix at the start and cognitive testing at the end.
The test items are made up in the style of common tests. None is copied from a real test."""
import math, re
from mtr_draw import *
def pt(p, x, y): return p.pt(x, y) if hasattr(p, 'pt') else f(x)+' '+f(y)
def shape(p, P, fill): p.o.append('<path d="M'+'L'.join(pt(p, *q) for q in P)+f'z" fill="{fill}" stroke="none"/>')
def dna(p, x0, x1, y=0, amp=3.3, turn=15.5):
    """Two strands that cross every half turn, with base pairs between them. The front strand breaks the back one."""
    n = max(1, round((x1-x0)/turn*2)); h = (x1-x0)/n; Y = lambda t, s: y-s*amp*math.sin(math.pi*t)
    for i in range(n):
        for t in (.22, .41, .59, .78): p.line(x0+(i+t)*h, Y(t, 1), x0+(i+t)*h, Y(t, -1), .6)
    def side(s, a, b): p.path('M'+'L'.join(f(x0+(a+(b-a)*k/10)*h)+' '+f(Y(a+(b-a)*k/10, s)) for k in range(11)), 1.05)
    for i in range(n):                      # at each crossing the two strands take turns in front
        side(1, i+(.13 if i and i % 2 else 0), i+1-(.13 if i < n-1 and i % 2 == 0 else 0)) if i % 2 == 0 else side(1, i+.13, i+1)
        side(-1, i, i+1) if i % 2 == 0 else side(-1, i, i+1-(.13 if i < n-1 else 0))
        if i and i % 2 == 0: pass
GLYPH = {'1': 'M.15 .2L.55 0L.55 1', '2': 'M0 .25C0 -.1 1 -.1 1 .3C1 .55 .3 .7 0 1L1 1', '3': 'M0 0L.95 0L.45 .4C1.15 .4 1.15 1 .45 1C.2 1 .1 .95 0 .85',
 '4': 'M.75 1L.75 0L0 .68L1 .68', 'A': 'M0 1L.5 0L1 1M.2 .65L.8 .65', 'B': 'M.05 1L.05 0L.5 0C.95 0 .95 .47 .5 .47L.05 .47M.5 .47C1.1 .47 1.1 1 .5 1L.05 1', 'C': 'M1 .15C.6 -.15 0 0 0 .5C0 1 .6 1.15 1 .85',
 # invented symbols
 'a': 'M0 1L0 .3L1 .3M.5 .3L.5 1', 'b': 'M0 .5L.5 0L1 .5M.5 0L.5 1', 'c': 'M0 .15L1 .15L.5 1z', 'd': 'M0 0L1 1M0 1L.5 .5', 'e': 'M0 .75C.1 0 .9 0 1 .75M.5 .55L.5 1'}
def glyph(p, g, x, y, w, h, sw=.55):
    d = re.sub(r'(-?[\d.]+) (-?[\d.]+)', lambda m: f(x-w/2+float(m[1])*w)+' '+f(y-h/2+float(m[2])*h), GLYPH[g]); p.path(d, sw)
def trail(p, x, y=0):
    P = [(3, 0, '1'), (10, -2.7, 'A'), (15.5, 2.5, '2'), (22, -2.5, 'B'), (28, 0, '3')]
    p.path('M'+'L'.join(f(x+a)+' '+f(y+b) for a, b, _ in P), .7)
    for a, b, g in P: p.dot(x+a, y+b, 2.55); p.hole(x+a, y+b, 2.0); glyph(p, g, x+a, y+b, 1.35, 2.1, .5)
    return 31
def symbols(p, x, y=0):
    """A key: digits above, invented symbols below."""
    w, t, b = 5, y-4.6, y+4.6; X = x+4*w; shape(p, [(x, t), (X, t), (X, b), (x, b)], p.bg)
    p.path(f'M{f(x)} {f(t)}L{f(X)} {f(t)}L{f(X)} {f(b)}L{f(x)} {f(b)}L{f(x)} {f(t)}M{f(x)} {f(y-.6)}L{f(X)} {f(y-.6)}'+''.join(f'M{f(x+i*w)} {f(t)}L{f(x+i*w)} {f(b)}' for i in (1, 2, 3)), .6)
    for i in range(4): glyph(p, '1234'[i], x+(i+.5)*w, y-2.6, 1.4, 2.2, .5); glyph(p, 'abce'[i], x+(i+.5)*w, y+2, 2.4, 2.5, .6)
    return 4*w
def blocks(p, x, y=0, kind=0):
    """Four two-color blocks. Corners: which half of each block is filled (0-3), 4 full, 5 empty."""
    s = 4.3; T = [(2, 3, 1, 0), (0, 4, 4, 2), (3, 2, 5, 1)][kind]
    for i, k in enumerate(T):
        a, b = x+(i % 2)*s, y-s+(i//2)*s; Q = [(a, b), (a+s, b), (a+s, b+s), (a, b+s)]; shape(p, Q, p.bg)
        if k < 4: shape(p, [Q[k], Q[(k+1) % 4], Q[(k+2) % 4]], p.c)
        elif k == 4: shape(p, Q, p.c)
        q = [f(u)+' '+f(v) for u, v in Q]; p.path('M'+'L'.join(q+q[:1]), .55)
    return 2*s
def clock(p, x, y=0):
    r = 4.5; c = x+r; p.dot(c, y, r); p.hole(c, y, r-.75)
    for i in range(12):
        a = i*math.pi/6; u, v = math.sin(a), -math.cos(a); p.line(c+u*3.45, y+v*3.45, c+u*(2.6 if i % 3 == 0 else 3.1), y+v*(2.6 if i % 3 == 0 else 3.1)+1e-4, .45)
    p.path(f'M{f(c-1.7)} {f(y-.9)}L{f(c)} {f(y)}L{f(c+1.3)} {f(y-2)}', .7); return 2*r
ITEMS = [trail, lambda p, x, y: blocks(p, x, y, 0), symbols, clock, lambda p, x, y: blocks(p, x, y, 1)]
WIDE = [31, 8.6, 20, 9, 8.6]
def testing(p, x0, x1, y=0, start=0, gap=7, lead=4):
    """Test items threaded on the line, as many as fit."""
    k = []; x = lead
    i = start
    while True:
        w = WIDE[i % 5]
        if x+w+2 > x1-x0:
            if WIDE[(i+1) % 5]+x+2 > x1-x0 or len(k) > 40: break
            i += 1; continue
        k.append((i % 5, w)); x += w+gap; i += 1
    slack = (x1-x0-lead-sum(w for _, w in k)-gap*max(0, len(k)-1))/(len(k)+1) if k else 0
    at = x0; X = x0+lead+slack
    for i, w in k:
        p.line(at, y, X+(.5 if i == 0 else 0), y, .95); ITEMS[i](p, X, y); at = X+w-(.5 if i == 0 else 0); X += w+gap+slack
    p.line(at, y, x1, y, .95)
def end_strand(kind, c=SOFT, bg='#ffffff', W=430):
    p = Pen(c, bg); X = W/2-.6
    if kind == 'dna': p.line(-X, 5, -X+6, 5, 1); dna(p, -X+6, X-6, 5); p.line(X-6, 5, X, 5, 1)
    else: testing(p, -X, X, 5)
    return svg(p.group(), -W/2, 0, W, 10, 2)
