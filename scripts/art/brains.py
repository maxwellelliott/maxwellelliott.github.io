"""The figure in "Go big" on the home page: simulated people, not real ones.
Prints the SVG that is pasted into index.html. Never replace the simulation with anyone's real values.
Inputs are group summaries only. They come from 2,246 adults in ADNI, MCSA, ROSMAP and VETSA who were cognitively unimpaired at
their first scan and scanned at least twice, a year or more apart (left plus right hippocampus, FreeSurfer 6, longitudinal ComBat).
RATE is the mean and spread of true yearly change, after removing scan-to-scan noise with a random-effects model."""
import math, random
AGE = [60, 70, 80, 88]                                   # middle of the age groups 55-65, 65-75, 75-85, 85+
RATE = [(.56, .61), (.95, .88), (1.53, 1.26), (2.13, 1.40)]   # % lost a year: mean, standard deviation between people
SIZE = [7.61, 7.37, 6.73, 6.16]; SPREAD = .78             # cubic centimeters: mean, standard deviation
STUDIES = [('VETSA', 53, 70, 754), ('MCSA', 55, 87, 1787), ('ADNI', 62, 87, 2710), ('ROSMAP', 69, 93, 970)]   # ages 5th-95th percentile, people
def lerp(a, V):
    if a <= AGE[0]: return V[0]
    for i in range(3):
        if a <= AGE[i+1]: t = (a-AGE[i])/(AGE[i+1]-AGE[i]); return V[i]+t*(V[i+1]-V[i])
    return V[-1]
def loss(a, z):
    """Yearly loss in % for someone z standard units from typical. Log-normal, so a few people lose far more than most."""
    m, s = lerp(a, [r[0] for r in RATE]), lerp(a, [r[1] for r in RATE]); v = math.log(1+(s/m)**2); return math.exp(math.log(m)-v/2+math.sqrt(v)*z)
def path(a0, y0, z, years):
    P = [(a0, y0)]
    for _ in range(int(years*2)): a, y = P[-1]; P.append((a+.5, y*(1-loss(a, z)/200)))
    return P
LOW = (6.06, -2)                                         # starts low and stays nearly flat: size at 70, z (chosen to illustrate)
Z = 1.2816                                               # one person in ten is beyond this
def figure():
    W, H, L, R, T, B = 760, 700, 40, 146, 14, 36; x = lambda a: L+(a-50)/45*(W-L-R); y = lambda v: H-B-(v-4)/5.5*(H-T-B); o = []
    d = lambda P: 'M'+'L'.join(f'{x(a):.1f} {y(v):.1f}' for a, v in P)
    for v in range(4, 10): o.append(f'<path class="grid" d="M{L} {y(v):.1f}H{W-R}"/><text x="{L-10}" y="{y(v)+5:.1f}" text-anchor="end">{v}</text>')
    g = random.Random(7); n = 0
    while n < 190:
        s = g.choices(STUDIES, [q[3] for q in STUDIES])[0]; a = g.uniform(s[1], s[2]-3); z = g.gauss(0, 1); u = g.gauss(0, 1)
        P = path(a, lerp(a, SIZE)+SPREAD*(-.3*z+.954*u), z, g.uniform(3, 9)); P = [p for p in P if p[0] <= 94.5]
        if P[-1][1] < 4.1 or P[0][1] > 9.4: continue
        n += 1; o.append(f'<path class="sim" d="{d(P)}"/>')
    ends = []
    for y0, z, k, t in ((7.6, -Z, 'slow', 'Slow'), (7.6, 0, 'mid', 'Typical'), (*LOW, 'low', 'Low but stable'), (7.6, Z, 'fast', 'Fast')):
        P = path(70, y0, z, 15); o.append(f'<path class="halo" d="{d(P)}"/>'); ends.append((P, k, t))
    for P, k, t in ends:
        a, v = P[-1]; lost = 100*(1-v/P[0][1]); o.append(f'<path class="who who--{k}" d="{d(P)}"/><circle class="first" cx="{x(a):.1f}" cy="{y(v):.1f}" r="5"/>')
        o.append(f'<text class="lab" x="{W-R+8}" y="{y(v)-1:.1f}">{t}</text><text x="{W-R+8}" y="{y(v)+21:.1f}">{lost:.0f}% lost by 85</text><path class="lead" d="M{x(a)+8:.1f} {y(v):.1f}H{W-R+2}"/>')
    for v in (7.6, LOW[0]): o.append(f'<circle class="site" cx="{x(70):.1f}" cy="{y(v):.1f}" r="7"/>')
    low, fast = ends[2][0], ends[3][0]; i = next(i for i in range(len(low)) if fast[i][1] <= low[i][1]); t = (fast[i-1][1]-low[i-1][1])/((fast[i-1][1]-low[i-1][1])+(low[i][1]-fast[i][1]))
    cross, v = low[i-1][0]+t*.5, low[i-1][1]+t*(low[i][1]-low[i-1][1])          # where the two lines cross: same age, same size
    o.append(f'<path class="who" style="stroke-width: 1.5" d="M{x(cross):.1f} {y(v)+9:.1f}V{y(4.62):.1f}"/><circle class="open" cx="{x(cross):.1f}" cy="{y(v):.1f}" r="8"/>')
    for j, s in enumerate((f'Same size at {cross:.0f}.', 'One scan can’t tell them apart.')): o.append(f'<text class="lab" style="stroke: var(--page); stroke-width: 5; paint-order: stroke" x="{x(cross)+4:.1f}" y="{y(4.62)+20+j*22:.1f}" text-anchor="end">{s}</text>')
    b = H-B; o.append(f'<path class="axis" d="M{L} {b}H{W-R}"/>')
    for a in range(50, 96, 10): o.append(f'<text x="{x(a):.1f}" y="{b+24}" text-anchor="middle">{"age 50" if a == 50 else a}</text>')
    return f'<svg class="chart" viewBox="0 0 {W} {H}" role="img" aria-label="Simulated lines of hippocampus size from age 50 to 95. Three people start at the same size at 70. By 85 a slow-aging person has lost about {100*(1-ends[0][0][-1][1]/7.6):.0f} percent, a typical person {100*(1-ends[1][0][-1][1]/7.6):.0f} percent and a fast-aging person {100*(1-fast[-1][1]/7.6):.0f} percent. A fourth person starts smaller, loses only {100*(1-low[-1][1]/LOW[0]):.0f} percent, and is the same size as the fast-aging person at {cross:.0f}.">'+''.join(o)+'</svg>'
if __name__ == '__main__': print(figure())
