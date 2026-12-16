# Licence

This repository has two parts under two licences. Both allow any use, commercial included, with credit.

## 1. The data, pictures and text: CC BY 4.0

The tables in `data/` and `checks/`, the pictures in `img/` and `figures/`, the page in `docs/`, and the prose of this
repository (`README.md`, `METHOD.md`, `DATA.md`, `FACTS.md`, `CHANGELOG.md`, `llms.txt`) are made by Taza
(https://taza.ae/) and released under the **Creative Commons Attribution 4.0 International licence (CC BY 4.0)**:
https://creativecommons.org/licenses/by/4.0/

Credit: `Source: Taza (https://taza.ae), dubai-climate`.

They are derived from Copernicus data, whose own licence is kept:

- **ERA5** hourly data on single levels and **ERA5-Land** hourly data of the Copernicus Climate Change Service (C3S),
  implemented by ECMWF for the European Commission, licensed under CC BY 4.0 since 2 July 2025. Notice: "Contains
  modified Copernicus Climate Change Service information 2026. Neither the European Commission nor ECMWF is
  responsible for any use that may be made of the Copernicus information or data it contains." Datasets:
  doi:10.24381/cds.adbb2d47 and doi:10.24381/cds.e2161bac.
- The ERA5 values were read from Open-Meteo's open data on AWS (https://registry.opendata.aws/open-meteo/, CC BY 4.0;
  Zippenfenig 2023, doi:10.5281/zenodo.7970649) and from Google's ARCO-ERA5 copy.

The station comparisons in `checks/` use NOAA's GHCN-Daily and Global Hourly records for Dubai International airport
only to compute differences; no station values are republished.

The European Commission, ECMWF, Open-Meteo, Google and NOAA have not reviewed or endorsed this work.

## 2. The code: MIT

The code in `scripts/`, `tests/`, `notebooks/` and `docs/index.html` is released under the MIT licence:

> Copyright (c) 2026 Taza (https://taza.ae)
>
> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
> documentation files (the "Software"), to deal in the Software without restriction, including without limitation the
> rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit
> persons to whom the Software is furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all copies or substantial portions of the
> Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
> WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
> COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
> OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
