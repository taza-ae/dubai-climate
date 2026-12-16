# Method and limits

How the tables are made, what was checked, and where the numbers are weak.

## In one paragraph

Hourly ERA5 reanalysis values (temperature and dew point at 2 m, wind at 10 m, precipitation) are read for four grid
points over Dubai, every hour since 1 January 1940. From them come daily, monthly and yearly tables of the things a
household feels: evenings comfortable enough to sit outside, nights that do not cool down, humid hours, and cooling
degree days. Sea temperature comes from the same reanalysis at a sea point off Jumeirah. The grid values are compared
with the finer ERA5-Land grid and with the Dubai International airport weather station, and the differences are
published in [`checks/`](checks/).

## Source data

| What | Where it is read | Licence |
|---|---|---|
| ERA5 hourly, single levels: 2 m temperature, 2 m dew point, 10 m wind (u, v), precipitation | Open-Meteo's copy on AWS Open Data, `s3://openmeteo/data/copernicus_era5/` ([registry](https://registry.opendata.aws/open-meteo/)) | CC BY 4.0 |
| ERA5-Land hourly: 2 m temperature and dew point (for the check only) | `s3://openmeteo/data/copernicus_era5_land/` | CC BY 4.0 |
| ERA5 sea surface temperature | Google's ARCO-ERA5 copy, `gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3` | CC BY 4.0 (ERA5) |
| Station checks: NOAA GHCN-Daily `AEM00041194` and NOAA Global Hourly (ISD) `41194099999` | NCEI and `noaa-global-hourly-pds` on AWS | used for comparison only; no station values are republished |

Why these copies: Open-Meteo's free *API* is for non-commercial use only, and Taza is a company. The *bucket* is a
separate open-data copy under CC BY 4.0, read here directly without the API. Open-Meteo's bucket holds sea temperature
only from 2025, so sea temperature for the whole period comes from ARCO-ERA5.

Copernicus moved its data to the CC BY 4.0 licence on 2 July 2025. The attribution it asks for is reproduced in
[How to credit](README.md#how-to-credit).

ERA5 is a reanalysis: a weather model that is corrected, hour by hour, with every observation available at the time
(Hersbach et al. 2020, doi:10.1002/qj.3803; for 1940-1978, Soci et al. 2024, doi:10.1002/qj.4803). It is not a
measurement at one place. It is the standard long, gap-free, hourly record for places without a long public station
series, which is Dubai's case.

Open-Meteo stores values rounded to 0.05 °C for temperature; one value per hour was compared with ARCO-ERA5 and agreed
to that rounding (40.05 against 40.06 °C, 15 July 1985, 12:00 UTC, coastal point).

## The grid points

ERA5's grid is 0.25°, about 28 by 25 km at Dubai's latitude. One cell can hold sea, beach, towers and desert at once.
So the tables keep four points apart instead of averaging them:

| Point | Grid point | Land share | |
|---|---|---|---|
| `coast` | 25.25° N 55.25° E | 0.42 | Downtown, Jumeirah, Deira, the airport; part sea |
| `coast_west` | 25.00° N 55.00° E | 0.48 | Marina, Palm Jumeirah, Jebel Ali; part sea |
| `suburbs` | 25.00° N 55.25° E | 0.86 | Barsha South, JVC, Dubai Hills, Arabian Ranches |
| `inland` | 25.00° N 55.50° E | 1.00 | Academic City and the desert edge |

Land share is ERA5's land-sea mask, read from ARCO-ERA5. The README's headline uses `coast`, because that is where
most of the city's homes are and where the airport station sits.

## Coast and inland

What the sea does to one cell (1979-2025, [`checks/grid_cells_compared.csv`](checks/grid_cells_compared.csv)):

- The part-sea `coast` cell has days about 2.4 °C cooler than `inland` (mean maximum 32.0 against 34.4 °C) and nights
  about 1.8 °C warmer (mean minimum 24.0 against 22.2 °C). It counts 63 nights a year at or above 30 °C, against 43
  inland.
- **ERA5-Land**, at 0.1° and over land only, says something different: its cells by Downtown, Al Barsha and the
  airport count only 22-24 such nights a year. ERA5-Land leaves out the sea's warmth at night, and neither grid
  models the city's own heat.
- **The station sides with the part-sea cell, and goes further** (next section): the airport counts more hot nights
  than any grid cell. So for nights the coastal ERA5 cell is the least wrong of the grid values, and still low.

## Against the station

The only long public station record is Dubai International airport (OMDB, WMO 41194, 25.255° N 55.364° E, 10 m),
which lies inside the `coast` cell. NOAA's public copies stop in August 2025 and have gaps: GHCN-Daily has both daily
extremes on about 200 days a year, the hourly archive (ISD) is near complete from 2001, with a few thin years before. Years with fewer than 330
usable days are left out of yearly comparisons. Results, 1992-2024 (26 years with 330+ days,
[`checks/station_bias_summary.csv`](checks/station_bias_summary.csv)):

| | Station | ERA5 `coast` | ERA5-Land airport cell |
|---|---|---|---|
| Daily maximum, bias | | −1.4 °C | −0.2 °C |
| Daily minimum, bias | | −0.4 °C | −2.3 °C |
| Nights at or above 30 °C a year | 96 | 75 | 28 |
| Trend of the yearly mean minimum, per decade | +1.38 °C (1.14 to 1.61) | +0.70 °C (0.46 to 0.95) | +0.43 °C (0.19 to 0.67) |
| Trend of nights at or above 30 °C, per decade | +34 (28 to 39) | +18 | +8 |

Evening comfort, 1984-2024, 30 years with 90 % of evening hours reported
([`checks/station_bias_evening_summary.csv`](checks/station_bias_evening_summary.csv)):

| | Station | ERA5 `coast` |
|---|---|---|
| Pleasant evening hours a year (UTCI 9-26 °C, shade) | 916 | 972 |
| Trend per decade | −64 h (−80 to −47) | −43 h (−59 to −27) |

By month ([`checks/station_bias_evening_by_month.csv`](checks/station_bias_evening_by_month.csv)) the coastal cell is
about 1 °C cooler and 2-2.6 °C more humid (dew point) than the airport on summer evenings, and a little windier. The
two errors partly cancel in UTCI, which ERA5 puts 0.4-1.4 °C lower than the station. The largest difference in the
answer is in April (66 % of evening hours pleasant by ERA5, 51 % by the station) and November (72 % against 65 %).

**What this means.** ERA5 understates both the level and the rise of Dubai's warm nights and the loss of comfortable
evenings, at least at the airport. The direction of every trend in this repository agrees with the station; the size
is, if anything, conservative. Part of the station's faster warming is the city growing around it (an urban heat
island ERA5 does not model), and part may be changes at the station itself, which NOAA's files do not document.

## The comfort measure

"Fit for a balcony" uses the Universal Thermal Climate Index (UTCI), a "feels like" temperature for an outdoor person
built from a physiological model (Bröde et al. 2012, doi:10.1007/s00484-011-0454-1; Jendritzky, de Dear and Havenith
2012, doi:10.1007/s00484-011-0513-7). Its published assessment scale calls 9 to 26 °C "no thermal stress", 26 to
32 °C "moderate heat stress", 32 to 38 °C "strong" and 38 to 46 °C "very strong". Copernicus publishes a UTCI
dataset from ERA5 too; this repository computes its own so it can be hourly, local time and kept up to date.

Choices, and how they move the answer:

- **Shade.** Mean radiant temperature is set equal to air temperature: a covered balcony, or after sunset. In
  December the sun sets around 17:30 and in June around 19:15 (local time), so the first evening hour is in sunlight
  in summer; on an open, sunny balcony that hour feels hotter than shown.
- **Wind** is ERA5's 10 m wind, held within the formula's valid range of 0.5 to 17 m/s. A sheltered balcony has less
  wind, which feels hotter on a humid evening; a high one more.
- **Evening** is 18:00 to 23:59 local time, six hourly values a day.
- **Threshold.** [`balcony_threshold_sensitivity.csv`](data/balcony_threshold_sensitivity.csv) and
  [`img/thresholds.png`](img/thresholds.png) repeat the count with upper limits of 24, 26, 28, 30 and 32 °C. The loss
  between the 1980s and 2016-2025 is 10 to 15 % at the coast whichever limit is used, and every trend since 1979 is
  negative with a 95 % interval that excludes zero.

Pythermalcomfort 3.3.0 computes UTCI (the operational polynomial approximation). Relative humidity comes from
temperature and dew point with the Magnus formula (Alduchov and Eskridge 1996); wet-bulb temperature from Stull (2011,
doi:10.1175/JAMC-D-11-0143.1), which is accurate to about 1 °C.

## Trends and their uncertainty

- Trends are least-squares lines through yearly values, reported **per decade**, never as one year against another.
- The 95 % interval allows for one year resembling the next: the residuals' lag-1 autocorrelation shrinks the
  effective number of years (Santer et al. 2000), which widens the interval.
- Three starting years are given: 1950, 1979 and 1991. Decade means are in [`decades.csv`](data/decades.csv).

## How far back to trust it

- **From 1979** the modern satellite observing system feeds ERA5 everywhere, the Gulf included. This is the period
  to use for trends, and the README's trend numbers start there.
- **1940-1978** rests on far fewer observations, and very few over the Gulf. ECMWF says ERA5's uncertainty grows going
  back in time and in data-sparse places. In these tables the 1940s-1970s look flat or slightly cooler than the 1950s,
  with more scatter from year to year; the 1950s' extra hot nights are not confirmed by any public record. Use these
  decades as an approximate baseline, not for trends.
- **ERA5-Land** starts in 1950.
- **The latest months** are ERA5T, a preliminary version replaced by final ERA5 about two months later; the monthly
  update re-reads the last five months each time.
- **Sea temperature** in ERA5 is not modelled but taken from outside sea-temperature analyses whose source changed
  over the record, so small steps are possible. Each month's value is the mean of three daily samples; ERA5 sea
  temperature changes slowly from day to day, so this costs little accuracy, but it is not a full monthly mean.

## Other limits

- One value per grid point is not one street. Towers, asphalt and parks change the night by several degrees; ERA5 sees
  none of that.
- Rain in ERA5 is modelled, and over Dubai's few showers it is rough. The April 2024 storm is in the data but its
  total at any one place is not reliable. Use `precip_mm` and `rain_days_1mm` for broad seasons, not for floods.
- Dust and air quality are not included: no long open hourly record was found.
- The station comparison covers one site.

## Rebuilding

```bash
pip install -r requirements.txt
python scripts/fetch.py --cache cache          # about 20 minutes: reads a few grid cells from each yearly file
python scripts/build.py --cache cache --out data
python scripts/figures.py --data data
python scripts/checks.py --download --station station
python scripts/checks.py --cache cache --station station --out checks
```

`build.py` has no randomness and writes gzip files without a time stamp, so the same cache gives byte-identical
tables. Open-Meteo's yearly file for 2021 and its first rolling file overlap by about a week (late December 2021),
and the two copies differ in a few hours by up to a few hundredths of a degree; `fetch.py` always keeps the rolling
file's values there, so a fresh download gives the same cache. To rebuild a past release exactly, pass `--end` with that release's `through_month` from `data/meta.json`;
later ERA5T corrections can still change the latest months.

## References

- Alduchov, O. A. and Eskridge, R. E. (1996). Improved Magnus form approximation of saturation vapor pressure. Journal
  of Applied Meteorology 35, 601-609.
- Bröde, P. et al. (2012). Deriving the operational procedure for the Universal Thermal Climate Index (UTCI).
  International Journal of Biometeorology 56, 481-494. doi:10.1007/s00484-011-0454-1
- Copernicus Climate Change Service (2023). ERA5 hourly data on single levels from 1940 to present. C3S Climate Data
  Store. doi:10.24381/cds.adbb2d47
- Copernicus Climate Change Service (2019). ERA5-Land hourly data from 1950 to present. C3S Climate Data Store.
  doi:10.24381/cds.e2161bac
- Hersbach, H. et al. (2020). The ERA5 global reanalysis. Quarterly Journal of the Royal Meteorological Society 146,
  1999-2049. doi:10.1002/qj.3803
- Jendritzky, G., de Dear, R. and Havenith, G. (2012). UTCI: why another thermal index? International Journal of
  Biometeorology 56, 421-428. doi:10.1007/s00484-011-0513-7
- Menne, M. J. et al. (2012). An overview of the Global Historical Climatology Network-Daily database. Journal of
  Atmospheric and Oceanic Technology 29, 897-910. doi:10.1175/JTECH-D-11-00103.1
- Santer, B. D. et al. (2000). Statistical significance of trends and trend differences in layer-average atmospheric
  temperature time series. Journal of Geophysical Research 105, 7337-7356.
- Soci, C. et al. (2024). The ERA5 global reanalysis from 1940 to 2022. Quarterly Journal of the Royal Meteorological
  Society 150, 4014-4048. doi:10.1002/qj.4803
- Stull, R. (2011). Wet-bulb temperature from relative humidity and air temperature. Journal of Applied Meteorology and
  Climatology 50, 2267-2269. doi:10.1175/JAMC-D-11-0143.1
- Zippenfenig, P. (2023). Open-Meteo.com Weather API. Zenodo. doi:10.5281/zenodo.7970649
