"""Browser tab icon: Max's initials, ME, in the Old English strokes of the lab logo, thick enough to read at 16 pixels."""
import numpy as np
def smooth(P, n=30):
    P = np.array(P, float); Q = np.r_[[2*P[0]-P[1]], P, [2*P[-1]-P[-2]]]; o = []
    for i in range(1, len(Q)-2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, c, d = Q[i-1:i+3]
        o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    return np.r_[np.vstack(o), [P[-1]]]
def stroke(P, *w):
    """A curved stroke through P whose width runs through the values w."""
    q = smooth(P); t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None]; w = np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(w)), w)/2
    N = np.c_[-t[:, 1], t[:, 0]]*w[:, None]; return '<path d="M'+'L'.join(f'{x:.1f} {y:.1f}' for x, y in np.r_[q+N, (q-N)[::-1]])+'z"/>'
M = (stroke([(-14,-178),(8,-204),(32,-188),(34,-120),(32,-60),(14,-14),(-14,-4)], 5, 22, 22, 20, 5)
     + stroke([(34,-176),(58,-204),(82,-190),(84,-120),(84,-26)], 6, 20, 22, 20) + stroke([(84,-176),(108,-204),(134,-190),(138,-120),(136,-44),(148,-12),(172,-30)], 6, 20, 24, 22, 6))
E = (stroke([(82,-204),(44,-190),(14,-156),(4,-104),(16,-52),(50,-16),(92,-10),(128,-44)], 9, 25, 4) + stroke([(84,-200),(82,-120),(82,-36)], 17, 15, 13)
     + stroke([(88,-202),(108,-190),(126,-196),(140,-220)], 20, 14, 4) + stroke([(82,-120),(118,-120)], 14, 14))
def icon(ink='#ffffff', bg='#7a0019', gold='#c5a14e', bold=8, tall=1.48):
    w, at = 350, 200; k = 94/(w+bold+4); ky = k*tall
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" fill="{bg}"/>'
        f'<g transform="translate({50-(w/2-14)*k:.2f} {50+110*ky:.2f}) scale({k:.4f} {ky:.4f})"><g fill="{ink}" stroke="{ink}" stroke-width="{bold}" stroke-linejoin="round">{M}'
        f'<g transform="translate({at} 0)">{E}</g></g><ellipse cx="{at+128}" cy="-120" rx="17" ry="{17/tall:.1f}" fill="{gold}"/></g></svg>\n')
