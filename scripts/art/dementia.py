"""New dementia diagnoses by age and birth cohort, and a smooth curve through them.
Counts are Table 2 of Sullivan et al. 2019, J Gerontol A 74(9):1439-1445, doi:10.1093/gerona/gly236."""
import numpy as np
AGES = [67.5, 72.5, 77.5, 82.5, 87.5, 92.5]          # middle of <70, 70-75, 75-80, 80-85, 85-90, 90+
TABLE = {                                             # cohort: (cases, person-years) at each age
    (1902, 1911): ([0, 0, 0, 15, 36, 12], [0, 0, 328.04, 850.69, 591.17, 182.55]),
    (1912, 1921): ([0, 7, 35, 34, 21, 26], [663.53, 2684.76, 3233.16, 1561.3, 663.6, 618.74]),
    (1922, 1931): ([0, 1, 5, 15, 36, 2], [500.9, 548.36, 1031.21, 2015.22, 1563.51, 227.44]),
    (1932, 1941): ([1, 3, 6, 2, 0, 0], [588.19, 1740.84, 1391.4, 281.5, 0.15, 0])}
def _fit():
    """Poisson regression: log rate = b0 + b1 age + b2 age^2 + b3 birth year, weighted by time at risk."""
    X, y, t = [], [], []
    for (a, b), (cases, py) in TABLE.items():
        for age, c, p in zip(AGES, cases, py):
            if p > 0: u = (age-80)/10; X.append([1, u, u*u, ((a+b)/2-1920)/10]); y.append(c); t.append(p/100)
    X, y, t = map(np.array, (X, y, t)); B = np.array([0., 0, 0, 0])
    for _ in range(60):
        m = t*np.exp(X@B); B = B+np.linalg.solve((X.T*m)@X, X.T@(y-m))
    m = t*np.exp(X@B); dev = 2*np.sum(np.where(y > 0, y*np.log(np.maximum(y, 1e-9)/m), 0)-(y-m))
    return B, dev, len(y)-4
B, DEVIANCE, DF = _fit()
def rate(age, born):
    """New cases per 100 people per year."""
    u = (np.asarray(age, float)-80)/10; return np.exp(B[0]+B[1]*u+B[2]*u*u+B[3]*(born-1920)/10)
if __name__ == '__main__':
    print('coef', B.round(3), 'deviance', round(DEVIANCE, 1), 'df', DF, 'change per decade of birth', round(float(np.exp(B[3])), 3))
    for (a, b), (c, p) in TABLE.items():
        print(a, b, 'seen', [round(100*x/q, 2) if q > 1 else None for x, q in zip(c, p)], 'fit', rate(AGES, (a+b)/2).round(2), 'total', sum(c), round(sum(p), 1), round(100*sum(c)/sum(p), 3))
    print('age 50, 60, 65, 95', [rate(x, y).round(2) for x in (50, 60, 65, 95) for y in (1902, 1941)])
