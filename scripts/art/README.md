# Drawings

`python3 scripts/art/draw.py assets/art` redraws every file in `assets/art`. It needs Python with numpy.

- `mtr_draw.py` draws one straight strand: DNA methylation, a protein, or a row of neurons.
- `ends.py` draws the DNA helix and the cognitive tests. The test items are invented; don't replace them with real ones.
- `dementia.py` holds the counts from Table 2 of [Sullivan and colleagues, 2019](https://doi.org/10.1093/gerona/gly236) and fits a smooth
  curve through them.
- `us80.csv` counts Americans aged 80 and over, from the UN's World Population Prospects (2024), processed by
  [Our World in Data](https://ourworldindata.org/grapher/population-by-five-year-age-group). The design page charts it.
- `hills.py` bends rows of neurons into the picture on the home page. Each line is one birth year, from 1902 at the back to 1938 at the
  front, and its height is the fitted rate of new dementia cases at each age. The cells along each line are decoration.
- `slices.py` draws the cartoon brain slices (needs shapely). Its output in `slices/` is read by `hills.py` and `draw.py`.
- `brains.py` prints the simulated figure in "Go big". It holds group averages only. Never put any person's real data in this repo.
- `logo/` holds the Elliott Lab logo. `draw.py` recolors it for each background and makes the browser icon from the plain version.

Files ending in `-night` are for the dark theme.
