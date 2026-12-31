"""The Stone Arch Bridge and downtown Minneapolis on the Mississippi. Buildings are simplified and not to scale."""
import math
import numpy as np
from hills import *
W, H = 340, 330
def wrap(o, bg, ink): return svg(f'<g fill="none" stroke="{ink}" stroke-linecap="round" stroke-linejoin="round"><rect stroke="none" width="{W}" height="{H}" fill="{bg}"/>'+''.join(o)+'</g>', 0, 0, W, H, 2)
def poly(P, fill, extra=''): return '<path stroke="none" fill="%s" d="M%sz"%s/>' % (fill, 'L'.join(f(x)+' '+f(y) for x, y in P), extra)
def bridge(bg, ink, far, sun, stone, inside, gold):
    o = [f'<circle cx="252" cy="74" r="30" fill="{sun}" stroke="none"/>']
    sea = 214; F = 250; cam = 7
    # skyline, left to right as seen from downstream: flour mill, Capella Tower, IDS Center, Wells Fargo Center
    R = lambda x, y, w, c=far: o.append(f'<rect stroke="none" x="{x}" y="{y}" width="{w}" height="{sea-y}" fill="{c}"/>')
    P = lambda pts, c=far: o.append(poly(pts, c))
    win = lambda x, y, nx, ny, dx, dy, w=1.1, h=2: o.append(''.join(f'<rect stroke="none" x="{f(x+i*dx)}" y="{f(y+j*dy)}" width="{w}" height="{h}" fill="{bg}"/>' for i in range(nx) for j in range(ny)))
    R(76, 158, 16); R(142, 166, 22); R(183, 150, 17); win(186, 155, 4, 8, 3.4, 5.5)
    R(92, 92, 23); o.append(f'<path d="M88.5 92Q103.5 86.5 118.5 92" stroke="{far}" stroke-width="3.2"/>'); win(95.5, 100, 5, 17, 3.9, 6)          # round crown
    R(121, 97, 22); R(118, 112, 28); o.append(f'<path d="M127 97V82M137 97V86" stroke="{far}" stroke-width="1.1"/>'); o.append(''.join(f'<path d="M{x} 102V206" stroke="{bg}" stroke-width=".8"/>' for x in (124.5, 128.3, 132, 135.7, 139.5)))
    P([(149, sea), (149, 128), (151.5, 128), (151.5, 113), (154, 113), (154, 103), (157, 103), (157, 97), (167, 97), (167, 103), (170, 103), (170, 113), (172.5, 113), (172.5, 128), (175, 128), (175, sea)])
    o.append(''.join(f'<path d="M{x} {y}V206" stroke="{bg}" stroke-width=".8"/>' for x, y in ((154.5, 118), (158.3, 108), (162, 102), (165.7, 108), (169.5, 118))))
    # flour mill: elevator house, sign and grain silos
    R(20, 146, 34, ink); R(26, 134, 20, ink); win(24, 152, 7, 2, 4, 6, 1.4, 2.4)
    o.append(f'<path d="M28 134V109M44 134V109M28 134L44 122M44 134L28 122" stroke="{ink}" stroke-width="1.1"/>'+''.join(f'<rect x="25.5" y="{y}" width="21" height="5.6" fill="{gold}" stroke="{ink}" stroke-width=".9"/>' for y in (106, 113, 120)))
    for i in range(8): x = 8+i*8.6; o.append(f'<path stroke="none" fill="{ink}" d="M{f(x)} {sea}V170Q{f(x+4.1)} 166.5 {f(x+8.6)} 170V{sea}z"/><path d="M{f(x)} {sea-6}V170Q{f(x+4.1)} 166.5 {f(x+8.6)} 170V{sea-6}" stroke="{bg}" stroke-width=".9"/>')
    o.append(poly([(-2, sea-6), (147, sea-5), (147, sea+1), (-2, sea+1)], ink))
    # the bridge, in perspective: plan position of a point s meters along it, t meters across
    n, span, top, spring = 17, 27, 25, 9
    def plan(s): return 66-.45*s+.00036*s*s, 44+s*.88
    def at(s, y, t=0):
        X, Z = plan(s); X2, Z2 = plan(s+.5); L = math.hypot(X2-X, Z2-Z); X -= t*(-(Z2-Z)/L); Z -= t*((X2-X)/L)
        return 170+F*X/Z, sea-3-F*(y-cam)/Z
    def hole(k, t=0):
        a, b = k*span+3.2, (k+1)*span-3.2; r = (b-a)/2; m = (a+b)/2
        return [at(a, -1, t)]+[at(m-r*math.cos(u), spring+r*math.sin(u), t) for u in np.linspace(0, math.pi, 24)]+[at(b, -1, t)]
    base = lambda t: [at(s, top, t) for s in np.linspace(-span, n*span, 90)]+[at(s, -1, t) for s in np.linspace(n*span, -span, 90)]
    body = 'M'+'L'.join(f(x)+' '+f(y) for x, y in base(0))+'z'; holes = ['M'+'L'.join(f(x)+' '+f(y) for x, y in hole(k))+'z' for k in range(-1, n)]
    o.append(f'<path stroke="none" fill="{inside}" d="{"".join(holes)}"/>')  # inside of each arch
    o.append(f'<path stroke="none" fill="{stone}" fill-rule="evenodd" d="{body}{"".join(holes)}"/>')
    rail = lambda y: 'M'+'L'.join(f(at(s, y)[0])+' '+f(at(s, y)[1]) for s in np.linspace(-span, n*span, 90))
    o.append(f'<path d="{rail(top-1.6)}" stroke="{bg}" stroke-width=".7"/>')
    for k in range(n, -1, -1):
        s = k*span; x, y = at(s, top); z = F/plan(s)[1]; h = max(3.4, 3.4*z); r = max(1.25, 1.0*z)
        o.append(f'<path d="M{f(x)} {f(y)}V{f(y-h)}" stroke="{stone}" stroke-width="{f(max(.7,.38*z))}"/><circle cx="{f(x)}" cy="{f(y-h)}" r="{f(r)}" fill="{gold}" stroke="{stone}" stroke-width="{f(max(.6,.3*z))}"/>')
    # the river: smooth lines, wider apart and thicker toward the viewer
    o.append(f'<rect stroke="none" x="0" y="{sea}" width="{W}" height="{H-sea}" fill="{bg}"/>'); y = sea+7
    for j, (k, g) in enumerate(((.62, 11), (.72, 13.5), (.84, 16.5), (.98, 20), (1.14, 24), (1.3, 28))):
        o.append('<path d="M'+'L'.join(f(x)+' '+f(y+2.6*k*math.sin(x/(34*k)+j*1.9)+1.2*k*math.sin(x/(15*k)+j)) for x in range(-4, W+5, 2))+f'" stroke-width="{f(1.5*k)}"/>'); y += g
    return wrap(o, bg, ink)
