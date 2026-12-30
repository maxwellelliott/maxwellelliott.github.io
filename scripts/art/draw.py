"""Art for the personal site. Run in this folder: python3 art_site.py <repo>/assets/art"""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
from hills import *
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
W = 590; X = W/2-.6
def row(kind, c, bg):
    if kind == 'neuron' or kind == 'cerebellum':
        p = Pen(c, bg); neurons(p, [(5, X, 1, cells(0 if kind == 'neuron' else 2, X))]); return svg(p.group(), -W/2, 0, W, 10, 2)
    return end_strand(kind, c, bg, W) if kind in ('dna', 'testing') else strand(kind, c, bg, W)
w = lambda n, s: open(os.path.join(out, n+'.svg'), 'w').write(s)
NIGHT = '#1c0d11'
for k in ('dna', 'methylation', 'neuron', 'testing', 'cerebellum', 'tau', 'synuclein', 'gfap'):
    w('strand-'+k, row(k, SOFT, '#ffffff')); w('strand-'+k+'-night', row(k, '#a8707b', NIGHT))
w('strand-footer', row('neuron', PALE, MAROON))
w('hills', hills(brains=('on-pink', 15, 20, 60))); w('hills-night', hills(ink=PALE, bg=MAROON, brains=('gold', 15, 20, 60)))
for a, b in (('brains', 'brains_panel'), ('brains-night', 'brains_panel_dark')): w(a, re.sub(r'<metadata.*?</metadata>', '', open(os.path.join(HERE, 'slices', b+'.svg')).read(), flags=re.S))
