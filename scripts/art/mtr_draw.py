"""MTR logo and strands as SVG. Standard library only. Usage: python3 mtr_draw.py <output folder>"""
import math, os, sys
MAROON, GOLD, SOFT, PALE = '#7a0019', '#c5a14e', '#b0616f', '#dcb9bf'
# outlines of the two twins' strands, in tenths of a unit
TWIN_A = 'M-427 1286l-8 47-4 52 2 28 10 35 0 16-7 18-20 40-34 50-13 23-5 15-2 15 0 15 7 18 13 13 28 18 7 10-3 9-6 11-3 18 4 17 11 18 0 4-6 21 1 18 9 17 12 17 1 5-6 28-1 15 2 15 5 15 8 14 9 12 7 9 21 17 202 121 71 46 55 38 38-29-68-46-71-45-204-120-15-11-13-14-7-16-1-7 0-8 5-21 1-19-4-15-19-28 0-3 5-20 0-19-15-27 12-27-1-18-8-17-10-11-31-21-4-4-2-11 1-9 8-16 40-59 19-35 10-22 5-15 2-15-1-16-8-33 1-19 3-22 10-35 21-61 18-43 21-36 28-38 36-41 52-45 101-81 195-159 141-111 51-36 18-21 8-13 4-15 2-24 1-6 13-20 3-14-1-15 5-19 1-15-7-22 21-19 8-12 3-7 2-15-5-18-29-52-8-29 2-18 10-35 5-35 2-28-3-28-5-23-9-27-12-25-18-28-17-21-28-26-28-19-23-13-43-18-47-13-71-11-36-3-2 2 2 3 69 17 44 13 32 14 28 16 35 25 23 24 18 25 19 37 16 49 9 45 1 20-2 20-8 35-2 16 3 27 9 26 7 14 18 30 6 14-3 6-17 15-9 11-3 7-3 10 0 7 8 21-5 26 0 14-1 6-12 22-3 11-1 23-2 6-5 8-12 13-59 36-143 108-195 159-114 88-39 34-26 25-24 27-18 22-20 30-14 25-16 32zM21 2245l120 99 113 88 33 28 26 24 24 27 26 33 20 30 22 38 25 52 22 55 38 108 4 20 0 8-7 18-10 21-5 15-2 11 2 19 5 15 20 34 92 126 9 18 5 19-2 14-3 5-6 5-66 30-12 8-10 14-1 17 5 22-1 3-14 16-8 16-2 15 6 25 0 6-14 28-4 18 2 19 4 11 17 31 2 7 0 7-3 16-5 9-10 16-13 14-14 12-28 18-26 15-43 18-100 34-24 12-18 11-21 17-17 20-14 22-9 21-9 37-3 38 4 39 5 22 8 25 16 34 26 39 40 45 17 17 10 8 3 1 3-3 0-4-39-59-22-38-9-21-9-30-6-31 0-32 5-41 8-27 12-25 12-17 19-20 14-10 36-19 99-36 42-19 23-13 28-19 11-10 18-20 13-24 4-10 5-15 1-16-1-15-5-15-17-31-4-13 2-6 10-21 5-14 1-19-6-21 0-4 17-23 5-17 0-7-5-25 6-5 63-29 15-11 9-12 2-6 3-11 0-18-6-27-11-25-91-127-16-27-4-16 1-7 20-40 4-15 2-16-1-12-4-28-17-81-8-28-12-34-25-54-20-36-19-30-21-29-27-31-24-26-26-24-41-34-104-80-126-103z'
TWIN_B = 'M-532 2818l-3 28 2 16 4 15 20 40 0 15-3 8-9 18-98 136-11 25-5 15-2 15 1 15 5 17 9 12 12 9 66 31 6 5-5 25 0 7 5 17 17 23 0 4-6 21 1 19 5 14 10 21 2 6-4 13-17 31-5 15-1 15 1 16 5 15 4 10 13 24 18 20 11 10 28 19 23 13 42 19 99 36 36 19 14 10 15 15 16 22 8 15 10 26 7 40 0 34-6 41-9 30-14 31-17 28-39 60 0 5 4 1 12-9 25-25 32-37 26-39 16-34 8-25 5-22 4-39-3-38-9-37-9-21-14-22-17-20-21-17-18-11-24-12-100-34-43-18-26-15-28-18-14-12-13-14-10-16-5-9-3-16 0-7 2-7 17-31 4-11 2-19-4-18-14-28 0-6 6-25-2-15-8-16-14-16-1-3 5-22-1-17-10-14-12-8-58-26-14-9-3-5-2-6 0-8 5-19 4-10 11-18 44-57 42-59 20-34 5-15 2-19-2-11-5-15-10-21-7-18 0-8 4-20 43-119 27-66 31-58 33-50 35-41 43-41 128-101 120-99 57-44 58-42 70-46 61-38 162-97 19-13 12-10 16-21 11-25 4-19-1-15-6-28 1-5 12-17 9-17 1-18-6-21 0-4 11-18 4-17-3-18-6-11-3-9 7-10 28-18 10-11 4-6 6-14 0-18-2-12-5-15-13-23-34-50-20-40-7-18 0-16 10-35 2-16-1-36-4-40-7-35-8-27-13-33-19-36-19-30-25-32-24-27-26-25-39-34-114-88-83-69-37 31 85 70 109 86 35 32 25 25 34 42 26 40 19 37 20 55 16 51 6 34 1 19-8 33-1 16 2 15 5 15 10 22 19 35 40 59 8 16 1 9-2 11-4 4-31 21-10 11-8 17-1 18 12 27-15 27 0 19 5 20 0 3-19 28-4 15 1 19 5 21-1 15-7 16-6 7-13 12-233 139-81 51-68 48-57 44-130 107-105 80-31 26-26 24-32 35-33 41-26 40-25 47-20 43-13 39-9 35zM-20 822l-120-93-67-48-50-30-12-13-7-14-1-23-4-14-11-19-1-6 0-14-5-26 8-21 0-7-3-10-3-7-9-11-17-15-3-6 6-14 18-30 7-14 9-26 3-27-2-16-6-23-3-20 0-23 2-19 7-35 12-39 14-31 15-25 19-24 16-16 25-19 28-17 31-14 33-12 92-24 1-2-2-2-48 4-47 8-46 11-35 12-34 17-29 18-29 25-25 29-13 18-13 25-8 21-8 27-4 28 0 36 6 39 10 35 2 18-8 29-29 52-5 18 2 15 3 7 8 12 21 19-7 22 1 15 5 19-1 11 2 15 14 23 1 6 2 24 4 15 8 13 9 12 21 18 39 27 174 137z'
f = lambda v: ('%.2f' % v).rstrip('0').rstrip('.') or '0'
class Pen:
    """Draws rows in one color. bg is the page color, used inside open dots."""
    def __init__(s, c, bg): s.c, s.bg, s.o = c, bg, []
    def path(s, d, w=.95): s.o.append(f'<path d="{d}" stroke-width="{w}"/>')
    def line(s, x0, y0, x1, y1, w=.95): s.path(f'M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}', w)
    def dot(s, x, y, r): s.o.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="{s.c}" stroke="none"/>')
    def hole(s, x, y, r): s.o.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{s.bg}" stroke="none"/>')
    def pill(s, x0, x1, y, h, open_=False):
        w = .85 if open_ else 0
        s.o.append(f'<rect x="{f(x0+w/2)}" y="{f(y-h/2+w/2)}" width="{f(x1-x0-w)}" height="{f(h-w)}" rx="{f((h-w)/2)}" ' + (f'fill="{s.bg}" stroke-width="{w}"/>' if open_ else f'fill="{s.c}" stroke="none"/>'))
    def site(s, x, y, b, r=1.85):          # b = share methylated, 0 to 1
        s.dot(x, y, r); h = .65*r*(1-b)**.6
        if h > .3: s.hole(x, y, h)
    def group(s): return f'<g fill="none" stroke="{s.c}" stroke-linecap="round" stroke-linejoin="round">' + ''.join(s.o) + '</g>'
# proteins: length, then features by residue. h coil, cc two twisted chains, b strand, o folded part or insert, r repeat, P phosphate (site, side, solid), ca calcium
PROTEIN = {
 'amyloid': (42, [('b',7,13),('b',17,20.6),('b',32,36.4),('b',39,42)]),
 'tau': (441, [('o',45,73),('o',74,102),('r',244,274),('r',275,305),('r',306,336),('r',337,368),('P',181,1,0),('P',217,1,1),('P',231,-1,0)]),
 'synuclein': (140, [('h',3,37),('h',45,92),('P',129,1,1)]),
 'nfl': (543, [('cc',80,128),('cc',133,243),('cc',249,396)]),
 'gfap': (432, [('cc',60,383)]),
 'tdp43': (414, [('o',2,77),('o',106,177),('o',192,259),('h',320,343),('P',409,1,1)]),
 's100b': (91, [('h',2,20),('h',29,38),('h',50,61),('h',70,83),('ca',24.5),('ca',65.5)])}
def protein(p, name, X, y):
    n, F = PROTEIN[name]; at = lambda a: -X+3.2+(a-.5)/n*2*(X-3.2); x = -X
    for q in sorted((q for q in F if q[0] not in ('P','ca')), key=lambda q: q[1]):
        a, b = at(q[1]), at(q[2]); L = b-a; p.line(x, y, a, y); x = b
        if q[0] in ('h','cc'):
            coil = q[0] == 'h'; k = max(1.5, round(L/3.7*2)/2) if coil else max(1, round(L/5.2)); N = int(k*(14 if coil else 10))
            for sg in ((1,) if coil else (1,-1)):
                pts = []
                for i in range(N+1):
                    t = i/N; e = math.sin(min(1, min(t,1-t)*k*4)*math.pi/2) if coil else 1
                    pts.append(f(a+t*L)+' '+f(y-sg*1.75*math.sin((2 if coil else 1)*math.pi*k*t)*e))
                p.path('M'+'L'.join(pts), .95 if coil else .8)
        elif q[0] == 'b':
            h = min(2.6, L*.6); p.o.append(f'<path d="M{f(a)} {f(y-.95)}H{f(b-h)}v-1.05L{f(b)} {f(y)}L{f(b-h)} {f(y+2)}v-1.05H{f(a)}z" fill="{p.c}" stroke="none"/>')
        else: p.pill(a+.3, b-.3, y, 4 if q[0] == 'o' else 2.9, q[0] == 'o')
    p.line(x, y, X, y)
    for q in F:
        if q[0] == 'P':
            e = y-q[2]*3.5; p.line(at(q[1]), y, at(q[1]), e, .8); p.dot(at(q[1]), e, 1.35)
            if not q[3]: p.hole(at(q[1]), e, .7)
        if q[0] == 'ca': p.dot(at(q[1]), y-2.5, 1.1)
# neurons: P pyramidal, C chandelier, B basket, S small filler (cortex); G granule, K Purkinje (cerebellum). Outlines in tenths of a unit, axon to the right
CELLS = {
 'P': 'M-114 -40l11 7 5 6 1 3-1 2-3 0-8-2-7-1-2 1 0 2 11 4 1 3-1 4 1 2 3 1 4-4 2 0 11 10 1 2-1 2-11 10-2 0-4-4-3 1-1 2 1 4-1 3-10 3-1 1 0 2 2 1 7-1 8-2 2 0 2 2-1 3-5 6-11 6 0 3 1 1 2 0 5-2 8-5 7-10 8-15 5-4 5-2 12 1 2 2 1 5 0 3-4 5-8 7 0 2 1 1 5-1 6-5 11-18 25 1 27 13 4 7-1 14 1 5 1 1 2 0 1-1 1-10 3-2 2 0 17 11 2 0 1-1 0-3-18-15-3-4-1-2 2-6 1-4 1-2 24-5 2-1 1-2 0-3-3-2-24-5-1-2-1-4-2-5 0-2 4-5 18-15 0-3-1-1-2 0-17 11-2 0-2 0-1-2-1-10-1-1-2 0-1 1-1 5 1 14-4 7-27 13-25 1-11-18-6-5-5-1-1 1 0 2 5 4 4 4 4 8 0 3 0 2-2 1-14 1-4-1-6-4-8-16-4-7-5-4-4-3-7-3-3 0zM10 1l-1 3-2 3-3 2-3 0-4-1-2-2-2-3 0-4 1-3 2-3 3-2 3 0 4 1 2 2 2 3z',
 'C': 'M-54 -44l0 2 17 12 1 3-1 2-7 3-6 1-8 0-1 1 0 3 5 1 7 0 21-5 6 5 4 4 1 2-2 5 0 5 2 11-9 9-4 1-19-5-7 0-4 1-1 1 0 2 1 1 8 0 6 1 7 3 1 2-1 3-17 12 0 3 1 1 2 0 30-18 14-11 7 0 5 0 6-3 5-7 19-3 3-2 0-3-2-3-19-3-6-7-6-3-5 0-7 0-12-10-32-19-2 0zM8 1l-1 3-2 2-3 2-3 0-3-1-2-2-2-3 0-3 1-3 2-2 3-2 3 0 3 1 2 2 2 3z',
 'B': 'M-25 5l2 1 1 2 0 2-2 1-25 8-9 3 0 3 2 1 14-4 19-2 9-2 2 0 1 2 0 2-7 14-3 8 0 3 2 0 2-1 17-27 4-2 2 1 6 11 6 7 8 6 3 0 0-3-5-5-5-6-3-8-3-7 3-6 19-3 2-1 1-2 0-3-2-2-19-3-4-5 1-4 4-10 4-6 7-7 0-3-3 0-8 6-6 7-6 11-2 1-4-2-4-7-9-13-4-7-1-1-3 0 0 3 3 8 7 14 0 2-1 2-2 0-9-2-19-2-14-4-2 0 0 2 0 2 5 2 10 4 20 5 3 2 1 2-1 2-2 1-18 0-10 1-6 2 0 2 0 2 2 0 5-1 6 0zM8 1l-1 3-2 2-3 2-3 0-3-1-2-2-2-3 0-3 1-3 2-2 3-2 3 0 3 1 2 2 2 3z',
 'S': 'M-33 -27l1 1 8 4 4 4-11-1-8-3-2 1 0 3 11 5 14 3 3 2 2 2-1 6 1 6-3 3-3 2-15 3-9 5 0 2 2 1 8-3 11-1-5 5-7 3-1 2 1 1 4 0 6-3 4-3 4-6 5-1 5-5 4 1 3-1 5-2 3-4 15-1 2-2 1-3-1-2-2-1-15-1-3-4-5-2-3-1-4 1-5-5-5-1-5-7-5-3-7-3-1 1zM5 1l-2 3-4 1-3-2-1-4 2-3 4-1 3 2z',
 'G': 'M-44 -37l-1 1 1 2 6 0 4 2-1 2-2 2-2 0-5 0-1 2 1 1 4 2 3 0 4-2 3-3 4 3 9 14 5 4-12-5-6-1-3-4-3-1-4-1-5 3 0 1 1 1 6 0 4 2-1 2-2 2-2 0-5 0-1 1 1 2 4 2 4-1 3-1 3-3 4 1 13 6 0 2-13 6-3 1-4-3-4-2-5 1-3 2 0 1 1 1 6 0 4 2-1 2-2 2-2 0-4 0-2 0 1 3 4 2 5-1 5-5 6-1 12-5-5 4-9 14-4 3-3-3-4-2-3 0-4 2-1 1 1 2 6 0 4 2-1 2-2 2-2 0-4 0-2 1 1 2 6 2 5-2 3-4 6-3 15-16 3-2 5 1 4 0 5-3 4-5 1-6-2-5-3-4-5-3-4 0-5 1-3-2-13-15-4-3-4-1-3-4-5-2-4 1zM5 1l-2 3-4 1-3-2-1-4 2-3 4-1 3 2z',
 'K': 'M-111 -35l1 1 22 2 11 3-14 4-19 1-2 2 2 3 23-1 23-5 5 1 4 3 3 3 3 6 2 8-21 1-14-4-9-2-18-1-2 2 0 2 1 1 19 1 13 4-13 4-19 1-2 2 2 3 11 0 12-2 19-5 21 1-3 9-4 6-3 3-4 3-7 0-13-4-10-1-18-1-2 1 0 3 1 1 19 1 14 4-14 3-19 2-2 2 1 2 2 0 15 0 10-1 15-4 13-2 5-3-3 7-6 5-7 3-11 3 0 2 1 2 8-1 6-1 6-3 6-5 6-8 3-9 0-5 6-11 11 2 5 3 15 7 8 0 4 0 5-3 7-6 24-6 2-1 1-2 0-3-2-2-25-6-7-6-5-3-4 0-8 0-15 7-5 3-11 2-6-11-1-8-4-10-4-4-4-4-11-5-10-1-2 1 0 1 1 3 10 2 9 4 4 4 3 7-5-3-12-1-13-4-10-2-19 0-1 1zM10 1l-1 3-2 3-3 2-4 0-3-1-3-2-2-3 0-4 1-3 2-3 3-2 4 0 3 1 3 2 2 3z',
}
BACK = {'P': 11.6, 'C': 5.4, 'B': 5.4, 'K': 10.9, 'G': 4.3, 'S': 2.3}   # how far the dendrites reach behind the cell body
def myelin(p, x, y, d, a0, a1, seg=7.4, node=1.5):
    room = a1-a0
    if room < 4: return
    k = max(1, int((room+node)/(seg+node))); sl = (room+node)/k-node
    for u in range(k): a, b = sorted((x+d*(a0+u*(sl+node)), x+d*(a0+u*(sl+node)+sl))); p.pill(a, b, y, 2)
def curve(p, a, b, c, d, w): p.path('M%s %sC%s %s %s %s %s %s' % tuple(map(f, (*a, *b, *c, *d))), w)
def neurons(p, rows, links=()):
    """rows: (y, half width, direction 1 or -1, [(cell, x), ...] in signal order). links: side branches (row, x, row, cell number, landing point)."""
    for j, (y, X, d, cells) in enumerate(rows):
        if not cells: p.line(-X, y, X, y, .85); p.pill(-X+2.5, -.75, y, 2); p.pill(.75, X-2.5, y, 2); continue
        k, x = cells[0]; a = -X-d*x if d > 0 else -X+x; e = -BACK[k]-(-.25 if k == 'G' else 1.3)
        if e-a > 1:                                  # fibre arriving at the first cell
            p.line(x+d*a, y, x+d*e, y, .85); p.dot(x+d*e, y, .8 if k == 'G' else .95)
            if e-a > 12: myelin(p, x, y, d, a+2.5, e-2.6)
        for i, (k, x) in enumerate(cells):
            q = lambda a, b=0: (x+d*a, y+b); ln = lambda a, b, w=.85: p.line(*q(a), *q(b), w)
            nk, nx = cells[i+1] if i+1 < len(cells) else (None, d*X); gap = d*(nx-x)
            if k in 'PK':
                a0 = 8.2 if k == 'P' else 5.6
                if not nk: ln(3, gap); myelin(p, x, y, d, a0, gap-1.6)
                elif nk == 'G': e = gap-5.2; ln(3, e); p.dot(*q(e), .8); myelin(p, x, y, d, a0, e-2)
                else:
                    e = gap-BACK[nk]-1.3; ln(3, e-3); myelin(p, x, y, d, a0, e-4)
                    for s in (-2.3, 2.3): curve(p, q(e-3), q(e-1.8), q(e-1.6, s*.87), q(e, s), .7); p.dot(*q(e, s), .95)
            elif k == 'G':                           # the axon splits in a T that crosses the Purkinje dendrites
                e = gap-12.25; ln(1, e, .7); p.line(*q(e, -4.7), *q(e, 4.7), .6)
                for s in (-3.35, -1.4, 1.4, 3.35): p.dot(*q(e+.1, s), .62)
            elif k == 'S':
                if nk: ln(2, gap-10.7); p.dot(*q(gap-10.7), .85)
                else: ln(2, gap); myelin(p, x, y, d, 4.2, gap-1.6)
            else:                                    # chandelier and basket cells reach the rows above and below
                ln(2, 5.2)
                if nk == 'S': ln(5, gap-3.05); p.dot(*q(gap-3.05), .75)
                for jj in (j-1, j+1):
                    P = [c for t, c in rows[jj][3] if t == 'P'] if 0 <= jj < len(rows) else []
                    if not P: continue
                    s = jj-j; px = min(P, key=lambda c: abs(c-x-d*(15 if k == 'C' else 8))); v = lambda a, b: (px-d*a, rows[jj][0]-s*b)
                    if k == 'C': curve(p, q(5.2), q(7.2), v(8.6,5.4), v(7.6,1.55), .65); T = [(7.6,1.55), (5.95,1.55), (4.3,1.55)]   # along the start of the axon
                    else: curve(p, q(5.2), q(7.4), v(-2.6,6.4), v(-3,1.95), .65); T = [(-3,1.95), (-1.45,2.35), (.1,2.95)]          # around the cell body
                    p.path('M'+'L'.join('%s %s' % tuple(map(f, v(*t))) for t in T), .5)
                    for t in T: p.dot(*v(*t), .62)
            p.o.append(f'<path transform="translate({f(x)} {f(y)}) scale({f(.1*d)} .1)" d="{CELLS[k]}" fill="{p.c}" fill-rule="evenodd" stroke="none"/>')
    for j, a, jj, i, (u, v) in links:
        y, y2, d2 = rows[j][0], rows[jj][0], rows[jj][2]; s = jj-j; t = (rows[jj][3][i][1]+d2*u, y2-s*v); D = 1 if t[0] > a else -1; g = abs(t[0]-a)
        curve(p, (a, y), (a+D*min(1.6, .4*g), y+s*4), (t[0]-D*min(1.2, .3*g), y+s*2.8), t, .65); p.dot(*t, .8)
def methylation(p, X, y):
    p.line(-X, y, X, y, 1); N = 40; x = -X+9
    for i in range(N):                      # left is young, right is old
        j = (i*37 % 11)/11-.5; u = min(1, max(0, ((x+X)/(2*X)-.5+j*.3)*2+.5)); p.site(x, y, u if i % 2 else 1-u, 2.1)
        x += (6.2 if i % 2 == 0 else 15)+(i*29 % 7)*.75
        if x > X-6: break
TOP = [c for t in (-201, -58, 85) for c in (('P',t), ('C',t+36), ('S',t+48.6), ('P',t+66), ('B',t+108), ('S',t+122))]
UNDER = [('P', t+o) for t in (85, -58, -201) for o in (115.9, 51.2)]
def strand(kind, color=SOFT, bg='#ffffff', W=430):
    """One row, or two for 'cortex', where chandelier and basket cells reach the row below."""
    p = Pen(color, bg); X = W/2-.6
    if kind == 'cortex': neurons(p, [(5.2, X, 1, TOP), (15.6, X, -1, UNDER)]); return svg(p.group(), -W/2, 0, W, 20.8, 2)
    if kind == 'methylation': methylation(p, X, 5)
    elif kind == 'neuron': neurons(p, [(5, X, 1, TOP)])
    elif kind == 'cerebellum': neurons(p, [(5, X, 1, [c for i in range(8) for c in (('G', -207+53.6*i), ('K', -187.5+53.6*i))])])
    else: protein(p, kind, X, 5)
    return svg(p.group(), -W/2, 0, W, 10, 2)
def svg(body, x, y, w, h, k=1): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="{w*k}" height="{h*k}">{body}</svg>'
YOUNG = [(8.2,16.6),(15.1,23.4),(22,25.8),(28.9,25.4),(35.8,24.7),(42.7,27.3),(49.6,25.3),(56.5,25),(63.4,21.5),(70.3,12)]
MIDDLE = [(102,9.5,''),(110.6,20.4,'amyloid'),(119.2,28.8,'synuclein'),(127.8,33.6,'nfl'),(136.4,35.8,'s100b'),(145,35.1,'tdp43'),(153.6,37.7,'gfap'),(162.2,42.7,'tau'),(170.8,37.8,'synuclein'),(179.4,37.7,'tdp43'),(188,36.1,'nfl'),(196.6,26,'amyloid'),(205.2,11.7,'')]
C1, C2, C3 = [('C',-20.2),('S',-7.6),('P',10)], [('P',26.5),('P',-5)], [('P',-27),('B',18.6),('S',32.7)]
OLDER = list(zip([12.7,26,35.4,41,44.4,43.8,45.9,53.4,47.1,44.6,43.6,41.4,18.7], [[], [('P',-5)], C1, C2, C3, C2, C1, C2+[('P',-36.5)],   # cortex
    [('G',-39),('K',-19.5),('G',9),('K',28.5)], [('G',22),('K',2.5)], [('G',-34),('K',-14.5),('G',11.5),('K',31)], [('G',19),('K',-.5)], [('G',-11.5),('K',8)]]))   # cerebellum
LINKS = [(3,11.3,2,2,(4,5.6)),(3,-21.7,4,0,(3.9,5.6)),(5,11.3,6,2,(4,5.6)),(5,-22.7,6,0,(-5.4,5.5)),(6,26.6,7,0,(-7.3,3.8)),(9,-12.8,10,1,(0,2.95)),(11,-28.9,10,0,(0,2.3))]
def helix(a=MAROON, b=GOLD, pattern=SOFT, bg='#ffffff'):
    """The mark. pattern=None gives the plain helix for icons."""
    o = ''
    if pattern:
        p = Pen(pattern, bg); drift = {(5,0):-.45,(6,1):.5,(7,0):-.6,(8,1):.65}
        for j, (y, X) in enumerate(YOUNG):  # each row is a later age; left and right are the two twins
            p.line(-X, y, X, y, 1); t = j/9
            gain, lose = (min(1, max(0, (t-m)*2.1+.5)) for m in (.55, .42)); sites = [(.34, gain), (.71, 1-lose)] if X > 17 else [(.5, 1)]
            for s in (-1, 1):
                for k, (fr, v) in enumerate(sites): p.site(s*fr*X, y, min(1, max(0, v+(drift.get((j,k), 0) if s > 0 else 0))))
        for y, X, name in MIDDLE:
            if name: protein(p, name, X, y)
            else: p.line(-X, y, X, y)
        neurons(p, [(237.4+10.4*j, X, -1 if j % 2 else 1, c) for j, (X, c) in enumerate(OLDER)], LINKS)
        o = p.group()
    return o + f'<path transform="scale(.1)" d="{TWIN_B}" fill="{b}"/><path transform="scale(.1)" d="{TWIN_A}" fill="{a}"/>'
def logo(a=MAROON, b=GOLD, pattern=SOFT, bg='#ffffff', text=None):
    """The mark with the name. The name is live text, so Frank Ruhl Libre must be loaded or it falls back to Georgia."""
    t = ''.join(f'<text x="116" y="{y}">{w}</text>' for y, w in ((150.5,'Minnesota'),(226,'Twin'),(301.5,'Registry')))
    return svg(helix(a, b, pattern, bg) + f'<g fill="{text or a}" font-family="Frank Ruhl Libre,Georgia,serif" font-weight="700" font-size="74">{t}</g>', -106, -10, 580, 419)
if __name__ == '__main__':
    d = sys.argv[1] if len(sys.argv) > 1 else '.'; os.makedirs(d, exist_ok=True)
    W = lambda n, s: open(os.path.join(d, n+'.svg'), 'w').write(s)
    for k in ['methylation', 'neuron', 'cortex', 'cerebellum', *PROTEIN]: W('strand_'+k, strand(k)); W('strand_'+k+'_on-maroon', strand(k, PALE, MAROON))
    M = (-106, -10, 212, 419)
    W('logo', logo()); W('logo_on-maroon', logo('#ffffff', GOLD, PALE, MAROON)); W('logo_maroon-only', logo(MAROON, MAROON, MAROON)); W('logo_black', logo('#111111', '#111111', '#111111'))
    W('mark', svg(helix(), *M)); W('mark_on-maroon', svg(helix('#ffffff', GOLD, PALE, MAROON), *M))
    W('icon', svg(helix(pattern=None), *M)); W('icon_on-maroon', svg(helix('#ffffff', GOLD, None), *M))
