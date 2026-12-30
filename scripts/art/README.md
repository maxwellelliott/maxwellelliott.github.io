# Drawings

`python3 scripts/art/draw.py assets/art` redraws every file in `assets/art`. It needs Python with numpy.

- `mtr_draw.py` draws one straight strand: DNA methylation, a protein, or a row of neurons.
- `hills.py` bends strands into the picture on the home page. Each line is one year, from 1940 at the back to 2020 at the
  front, and its shape is the spread of ages at death at that year's US death rates. The details along each line are decoration.
- `lifespan_us_1940_2020.npy` holds the death rates (110 ages, 2 sexes, 81 years), copied from the table `survexp.us` in the
  R package [survival](https://cran.r-project.org/package=survival), version 3.8-13.

Files ending in `-night` are for the dark theme.
