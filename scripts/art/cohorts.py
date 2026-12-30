"""New dementia cases by age and birth year, combined from seven long-running studies, as group figures only.
Rates and the change per decade: Alzheimer Cohorts Consortium, Wolters, Chibnik, Waziry et al. 2020, Neurology 95(5):e519-e531,
doi:10.1212/WNL.0000000000010022, Tables 2 and 3 (49,202 people, 4,253 new cases).
The change is a hazard ratio per calendar decade at a given age. People who reach an age ten years later were born ten years later,
so at a fixed age it is also the ratio between birth years a decade apart."""
import numpy as np
AGES = np.array([67.5, 72.5, 77.5, 82.5, 87.5])
STUDIES = {                       # person-years, middle year of follow-up (approximate), new cases per 1,000 person-years at each age
    'PAQUID, France': (18513, 2001, [3.2, 5.9, 26.5, 43.6, 73.1]), 'Rotterdam Study, Netherlands': (74517, 2002, [5.7, 19.5, 37.2, 58.3, 97.0]),
    'Framingham Heart Study, US': (20615, 2000, [1.6, 9.7, 17.9, 41.0, 67.9]), 'Gothenburg studies, Sweden': (6368, 2001, [None, 8.0, 18.6, 43.2, 73.3]),
    'Cognitive Function and Ageing Study I, UK': (12850, 1994, [8.6, 11.0, 18.6, 41.2, 56.3]), 'Cognitive Function and Ageing Study II, UK': (25319, 2012, [5.0, 8.2, 16.4, 32.1, 42.2]),
    'Three-City Study, France': (53808, 2006, [2.0, 6.3, 12.8, 23.1, 48.2]), 'AGES-Reykjavik, Iceland': (22386, 2005, [4.5, 7.9, 15.7, 37.3, 66.3])}
TREND = {'PAQUID': (.75, .60, .94), 'Rotterdam': (.82, .73, .93), 'Framingham': (.93, .79, 1.11), 'Gothenburg': (.84, .60, 1.18), 'CFAS': (.93, .82, 1.05), 'Three-City': (.90, .71, 1.13)}
RATIO = .87                       # published pooled value, 95% CI .81 to .93
END = 2015                        # follow-up ended about here, so a line is dotted past age END - birth year
def pooled(ratio=RATIO):
    """Average log rate at each age as if every study were centered on 2000, weighted by person-years."""
    return np.array([np.average([np.log(r[i])-np.log(ratio)*(y-2000)/10 for _, y, r in STUDIES.values() if r[i]], weights=[p for p, _, r in STUDIES.values() if r[i]]) for i in range(5)])
C = np.polyfit((AGES-80)/10, pooled()+np.log(RATIO)*(AGES-80)/10, 2)     # moved from the year 2000 to people born in 1920
def rate(age, born):
    """New cases per 100 people per year, a smooth curve in age that shifts by RATIO for every ten birth years."""
    return np.exp(np.polyval(C, (np.asarray(age, float)-80)/10)+np.log(RATIO)*(born-1920)/10)/10
if __name__ == '__main__':
    l = np.log([v[0] for v in TREND.values()]); s = np.array([(np.log(c)-np.log(b))/3.92 for a, b, c in TREND.values()]); w = 1/s**2; m = (w*l).sum()/w.sum()
    print('pooled ratio, recomputed', np.exp([m, m-1.96/w.sum()**.5, m+1.96/w.sum()**.5]).round(3))
    print('pooled rates, year 2000, per 1,000', np.exp(pooled()).round(1), 'curve', [round(float(rate(a, 2000-a))*10, 1) for a in AGES])
    for b in (1902, 1920, 1938): print(b, 'per 100 a year at 50 60 70 80 90 95', rate([50, 60, 70, 80, 90, 95], b).round(2))
