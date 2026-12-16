# Data dictionary

Every table in [`data/`](data/) and [`checks/`](checks/), column by column. All files are UTF-8 CSV with a header row,
comma-separated, `.` as the decimal mark, empty cell = no value. Times are Dubai local time (UTC+4; the UAE has no
daylight saving). Temperatures are in °C.

## The four points

Each row belongs to one ERA5 grid point. ERA5 gives one value per point on a 0.25° grid (about 28 km east-west and
25 km north-south here); a value describes the whole cell around the point, not one street.

| `point` | ERA5 grid point | Land share of the cell | Covers, roughly |
|---|---|---|---|
| `coast` | 25.25° N 55.25° E | 0.42 | Downtown, Business Bay, Jumeirah, Deira, the airport. Part sea |
| `coast_west` | 25.00° N 55.00° E | 0.48 | Dubai Marina, JLT, Palm Jumeirah, Jebel Ali. Part sea |
| `suburbs` | 25.00° N 55.25° E | 0.86 | Al Barsha South, JVC, Dubai Hills, Motor City, Arabian Ranches |
| `inland` | 25.00° N 55.50° E | 1.00 | Academic City, the desert edge |

Sea temperature is read at the sea point 25.25° N 55.00° E (land share 0.00), off Jumeirah and the Palm. The same sea
value is joined to every point's rows.

Land share is ERA5's land-sea mask. A cell that is part sea has cooler days, warmer nights and more humid air than the
streets inland of it; see [`METHOD.md`](METHOD.md#coast-and-inland) for how much.

## Definitions used in many columns

| Term | Meaning |
|---|---|
| day | A local calendar day, 00:00 to 23:59 Dubai time, built from 24 hourly ERA5 values. Days with fewer than 24 values are left out (only 1 January 1940) |
| evening | The six local hours 18:00, 19:00, 20:00, 21:00, 22:00 and 23:00 |
| UTCI | Universal Thermal Climate Index, a "feels like" temperature for a person outdoors from air temperature, humidity and wind (Bröde et al. 2012). Computed here with mean radiant temperature equal to air temperature, that is in the shade or after sunset |
| pleasant | UTCI above 9 °C and up to 26 °C: "no thermal stress" on the UTCI assessment scale |
| night not below X | A day whose lowest hourly temperature is X °C or more (the ETCCDI "TN" index) |
| cooling degree days | For each day, how far the daily mean temperature (mean of 24 hours) is above a base temperature; summed over the month or year. See the [cooling degree days section](#cooling-degree-days-for-other-projects) |

## `monthly.csv`

One row per point and calendar month, January 1940 to the last complete month.

| Column | Meaning |
|---|---|
| `point` | One of `coast`, `coast_west`, `suburbs`, `inland` |
| `year` | Calendar year |
| `month` | Calendar month, 1-12 |
| `days` | Days in the month with all 24 hours |
| `tmean_c` | Mean of the daily mean temperatures, °C |
| `tmax_mean_c` | Mean of the daily maximum temperatures, °C |
| `tmin_mean_c` | Mean of the daily minimum temperatures, °C |
| `tmax_c` | Highest hourly temperature of the month, °C |
| `tmin_c` | Lowest hourly temperature of the month, °C |
| `dewpoint_mean_c` | Mean dew point at 2 m, °C |
| `rh_mean_pct` | Mean relative humidity, %, from temperature and dew point (Magnus formula, Alduchov and Eskridge 1996) |
| `days_tmin_ge20` | Days whose minimum stayed at or above 20 °C ("tropical nights" in the usual international sense) |
| `days_tmin_ge25` | Days whose minimum stayed at or above 25 °C |
| `days_tmin_ge28` | Days whose minimum stayed at or above 28 °C |
| `days_tmin_ge30` | Days whose minimum stayed at or above 30 °C: nights that never cool down |
| `days_tmax_ge35` | Days with a maximum of 35 °C or more |
| `days_tmax_ge40` | Days with a maximum of 40 °C or more |
| `days_tmax_ge45` | Days with a maximum of 45 °C or more |
| `rain_days_1mm` | Days with 1 mm of rain or more |
| `hours_wetbulb_ge28` | Hours with a wet-bulb temperature of 28 °C or more (Stull 2011 formula): sticky, hard-to-cool air |
| `hours_dewpoint_ge24` | Hours with a dew point of 24 °C or more: air that feels oppressive |
| `evening_hours` | Evening hours in the month (6 x `days`) |
| `evening_pleasant_hours` | Evening hours with UTCI above 9 °C and up to 26 °C |
| `evening_utci_le24_hours` | Evening hours with UTCI up to 24 °C |
| `evening_utci_le26_hours` | Evening hours with UTCI up to 26 °C (includes the rare cold hours below 9 °C) |
| `evening_utci_le28_hours` | Evening hours with UTCI up to 28 °C |
| `evening_utci_le30_hours` | Evening hours with UTCI up to 30 °C |
| `evening_utci_le32_hours` | Evening hours with UTCI up to 32 °C (the top of "moderate heat stress") |
| `evening_pleasant_share` | `evening_pleasant_hours` / `evening_hours`, 0 to 1 |
| `evening_utci_mean_c` | Mean evening UTCI, °C |
| `cdd18` | Cooling degree days, base 18 °C |
| `cdd24` | Cooling degree days, base 24 °C |
| `cdd_eurostat` | Cooling degree days by the Eurostat rule: daily mean minus 21 °C on days whose mean is above 24 °C, else 0 |
| `precip_mm` | Total precipitation, mm |
| `complete` | 1 if every day of the month is present, else 0 (the last month is complete; January 1940 lacks its first day) |
| `sea_temp_c` | Mean sea surface temperature at 25.25° N 55.00° E, °C, from three samples (the 5th, 15th and 25th at 12:00 UTC) |
| `sea_temp_samples` | Number of sea temperature samples in the month (3, fewer only in the last month) |

## `yearly.csv`

One row per point and complete calendar year, 1940 to the last complete year. Columns as in `monthly.csv`, summed or
averaged over the year, plus:

| Column | Meaning |
|---|---|
| `sea_temp_mean_c` | Mean of the twelve monthly sea temperatures, °C |
| `sea_temp_warmest_month_c` | Warmest monthly sea temperature of the year, °C |
| `sea_temp_months` | Months with a sea temperature (12) |

`complete` is 1 for years with 365 or 366 days (1940 has 365, lacking 1 January).

## `daily.csv.gz`

One row per point and local day: about 127,000 rows. Gzip-compressed CSV; `pandas.read_csv` opens it directly.

| Column | Meaning |
|---|---|
| `date` | Local date, YYYY-MM-DD |
| `point` | As above |
| `tmean_c` | Mean of the 24 hourly temperatures, °C |
| `tmax_c` | Highest hourly temperature, °C |
| `tmin_c` | Lowest hourly temperature, °C |
| `dewpoint_mean_c` | Mean dew point, °C |
| `rh_mean_pct` | Mean relative humidity, % |
| `wind_mean_ms` | Mean wind speed at 10 m, m/s |
| `wetbulb_max_c` | Highest hourly wet-bulb temperature, °C |
| `utci_max_c` | Highest hourly UTCI (shade), °C |
| `utci_min_c` | Lowest hourly UTCI (shade), °C |
| `precip_mm` | Precipitation, mm |
| `hours_wetbulb_ge28` | Hours with wet-bulb 28 °C or more |
| `hours_dewpoint_ge24` | Hours with dew point 24 °C or more |
| `evening_hours` | Evening hours present (6) |
| `evening_utci_mean_c` | Mean UTCI over the six evening hours, °C |
| `evening_pleasant_hours` | Evening hours with UTCI above 9 and up to 26 °C (0-6) |
| `evening_utci_le24_hours` | Evening hours with UTCI up to 24 °C (0-6) |
| `evening_utci_le26_hours` | Evening hours with UTCI up to 26 °C (0-6) |
| `evening_utci_le28_hours` | Evening hours with UTCI up to 28 °C (0-6) |
| `evening_utci_le30_hours` | Evening hours with UTCI up to 30 °C (0-6) |
| `evening_utci_le32_hours` | Evening hours with UTCI up to 32 °C (0-6) |
| `cdd18` | Cooling degree days of the day, base 18 °C: max(0, `tmean_c` − 18) |
| `cdd24` | Base 24 °C: max(0, `tmean_c` − 24) |
| `cdd_eurostat` | `tmean_c` − 21 if `tmean_c` > 24, else 0 |

## `comfort_by_decade_month_hour.csv`

How often each clock hour of each month was comfortable, by decade. This is the table behind the
[interactive page](https://taza-ae.github.io/dubai-climate/) (which reads the same numbers from `docs/comfort.json`).

| Column | Meaning |
|---|---|
| `point` | As above |
| `decade` | First year of the decade: 1940 = 1940-1949. The latest decade is not finished |
| `month` | 1-12 |
| `hour` | Local clock hour, 0-23 |
| `hours` | Hourly values behind the row (about 300 for a full decade) |
| `share_pleasant` | Share of those hours with UTCI above 9 and up to 26 °C, 0 to 1 |
| `share_utci_le24` | Share with UTCI up to 24 °C |
| `share_utci_le26` | Share with UTCI up to 26 °C |
| `share_utci_le28` | Share with UTCI up to 28 °C |
| `share_utci_le30` | Share with UTCI up to 30 °C |
| `share_utci_le32` | Share with UTCI up to 32 °C |
| `utci_median_c` | Median UTCI of those hours, °C |

## `normals.csv`

Monthly means over the WMO reference period 1991-2020 beside the last ten complete years, per point and month.
Each measure appears twice, with the suffix `_1991_2020` or `_last10`; the measures are the `monthly.csv` columns of
the same name.

| Column | Meaning |
|---|---|
| `point` | As above |
| `month` | 1-12 |
| `last10_years` | The years averaged in the `_last10` columns, for example 2016-2025 |
| `tmean_c_1991_2020` | `tmean_c`, mean over 1991-2020 |
| `tmean_c_last10` | `tmean_c`, mean over the last ten complete years |
| `tmax_mean_c_1991_2020` | as named |
| `tmax_mean_c_last10` | as named |
| `tmin_mean_c_1991_2020` | as named |
| `tmin_mean_c_last10` | as named |
| `dewpoint_mean_c_1991_2020` | as named |
| `dewpoint_mean_c_last10` | as named |
| `days_tmin_ge30_1991_2020` | as named |
| `days_tmin_ge30_last10` | as named |
| `days_tmax_ge40_1991_2020` | as named |
| `days_tmax_ge40_last10` | as named |
| `evening_pleasant_hours_1991_2020` | as named |
| `evening_pleasant_hours_last10` | as named |
| `evening_pleasant_share_1991_2020` | as named |
| `evening_pleasant_share_last10` | as named |
| `hours_wetbulb_ge28_1991_2020` | as named |
| `hours_wetbulb_ge28_last10` | as named |
| `cdd18_1991_2020` | as named |
| `cdd18_last10` | as named |
| `cdd24_1991_2020` | as named |
| `cdd24_last10` | as named |
| `sea_temp_c_1991_2020` | as named |
| `sea_temp_c_last10` | as named |
| `precip_mm_1991_2020` | as named |
| `precip_mm_last10` | as named |

## `decades.csv`

Means of `yearly.csv` by decade, complete years only. Columns as in `yearly.csv`, plus:

| Column | Meaning |
|---|---|
| `decade` | First year of the decade |
| `years` | Complete years in the decade (10, fewer for the latest) |
| `sea_temp_mean_c` | Mean yearly sea temperature, °C |

## `trends.csv`

Straight-line trends of yearly values, per decade, with a 95 % interval. The interval allows for one year resembling
the next (lag-1 autocorrelation of the residuals, effective sample size after Santer et al. 2000), so it is wider than
a plain regression would give.

| Column | Meaning |
|---|---|
| `point` | As above (sea temperature only on `coast` rows) |
| `metric` | Column of `yearly.csv` the trend is fitted to |
| `label` | The metric in words, with its unit |
| `from_year` | First year of the fit: 1950, 1979 or 1991 |
| `to_year` | Last year of the fit: the last complete year |
| `slope_per_decade` | Change per ten years, in the metric's unit |
| `ci95_low` | Lower end of the 95 % interval of the slope |
| `ci95_high` | Upper end of the 95 % interval |
| `n_years` | Years in the fit |
| `r1` | Lag-1 autocorrelation of the residuals (negative values set to 0) |
| `n_effective` | Effective number of independent years |
| `p_value` | Two-sided p-value of the slope against zero, with the effective sample size |
| `note` | Which period this is and how far to trust it |

**Use the 1979 rows.** The 1950 rows reach back into years when ERA5 had few observations over the Gulf; see
[`METHOD.md`](METHOD.md#how-far-back-to-trust-it).

## `balcony_threshold_sensitivity.csv`

How the pleasant-evening answer moves with the comfort limit.

| Column | Meaning |
|---|---|
| `point` | As above |
| `utci_upper_c` | Upper UTCI limit: 24, 26, 28, 30 or 32 °C |
| `hours_per_year_1980s` | Mean evening hours a year at or under the limit, 1980-1989 |
| `hours_per_year_last10` | The same over the last ten complete years |
| `change_pct` | Percentage change between the two |
| `trend_1979_per_decade` | Trend since 1979, hours per decade |
| `trend_ci95_low` | Lower end of its 95 % interval |
| `trend_ci95_high` | Upper end of its 95 % interval |

## `meta.json`

Last month included (`through_month`), last complete year, the points with their grid cells and land shares, the
evening hours and the UTCI band. Read it to label charts.

## Cooling degree days, for other projects

The `cdd18`, `cdd24` and `cdd_eurostat` columns are meant to be joined to energy and bill models.

- **Source temperature.** Daily mean = mean of 24 hourly ERA5 2 m temperatures over the local day. Not (max+min)/2:
  at the coastal point (max+min)/2 runs 0.17 °C higher on average since 1979, and 0.4 °C higher in August.
- **Bases.** 18 °C is the base most international comparisons use; 24 °C is
  closer to a set point people actually run air conditioning at in the Gulf. Eurostat's rule (mean above 24 °C, then
  minus 21 °C) is there for comparisons with EU statistics.
- **Which point.** For homes on the coast strip (most of Dubai's flats) use `coast` or `coast_west`; for villa
  communities inland use `suburbs`. Since 1979 the part-sea coastal cells read 2 % (`coast`) and 5 % (`coast_west`)
  lower in yearly `cdd18` than the `inland` cell.
- **Monthly and yearly sums.** `monthly.csv` and `yearly.csv` sum the daily values; the daily file has them per day.
- **Known bias.** Against the airport station ERA5's coastal cell is about 1.4 °C cooler by day and 0.4 °C cooler by
  night (1992-2024), so its degree days are on the low side for the city's built-up parts; see `checks/`.
- **Stability.** The definitions will not change within version 1. A new base would be a new column.

## `checks/`

Comparisons, not data to quote on their own. No station series is republished: only differences and counts.

### `grid_cells_compared.csv`

Each ERA5 point and four ERA5-Land points (0.1° grid, about 10 km, land cells only), 1979 to the last complete year.

| Column | Meaning |
|---|---|
| `point` | ERA5 point name, or `land_downtown` (25.2° N 55.3° E), `land_marina` (25.1° N 55.2° E), `land_airport` (25.3° N 55.4° E), `land_inland` (25.0° N 55.5° E) |
| `source` | `ERA5` or `ERA5-Land` |
| `cell` | Grid point, latitude and longitude |
| `from_year` | First year compared |
| `to_year` | Last year compared |
| `tmax_mean_c` | Mean daily maximum, °C |
| `tmin_mean_c` | Mean daily minimum, °C |
| `nights_tmin_ge28_per_year` | Days a year with a minimum of 28 °C or more |
| `nights_tmin_ge30_per_year` | Days a year with a minimum of 30 °C or more |
| `nights_ge30_1979_1988` | The same, mean of 1979-1988 |
| `nights_ge30_last10` | The same, mean of the last ten years |
| `tmin_trend_per_decade` | Trend of the yearly mean minimum, °C per decade |
| `tmin_trend_ci95_low` | Lower end of the 95 % interval |
| `tmin_trend_ci95_high` | Upper end of the 95 % interval |
| `nights30_trend_per_decade` | Trend of nights at or above 30 °C, days per decade |
| `nights30_trend_ci95_low` | Lower end of the 95 % interval |
| `nights30_trend_ci95_high` | Upper end of the 95 % interval |

### `station_bias_daily_by_month.csv`

Grid values minus the Dubai International airport station (OMDB, WMO 41194, 25.255° N 55.364° E), by month.

| Column | Meaning |
|---|---|
| `station_source` | `GHCN-Daily max/min` (the station's reported daily extremes) or `Global Hourly, hourly max/min` (highest and lowest of the hourly reports, local day, 20 or more reports) |
| `model` | Grid point compared |
| `month` | 1-12 |
| `days` | Matched days |
| `tmax_bias_c` | Mean of grid minus station daily maximum, °C (negative = grid cooler) |
| `tmin_bias_c` | Mean of grid minus station daily minimum, °C |
| `tmax_mae_c` | Mean absolute difference of daily maxima, °C |
| `tmin_mae_c` | Mean absolute difference of daily minima, °C |
| `tmax_corr` | Correlation of daily maxima |
| `tmin_corr` | Correlation of daily minima |

### `station_bias_summary.csv`

Years with 330 or more matched days (from the hourly reports), so counts can be compared.

| Column | Meaning |
|---|---|
| `model` | Grid point compared |
| `years_used` | Years used |
| `first_year` | First year used |
| `last_year` | Last year used |
| `tmax_bias_c` | Mean grid minus station daily maximum, °C |
| `tmin_bias_c` | Mean grid minus station daily minimum, °C |
| `nights_ge30_per_year_station` | Station nights at or above 30 °C a year (matched days, scaled to 365) |
| `nights_ge30_per_year_model` | The grid's count on the same days |
| `tmin_trend_station_per_decade` | Station trend of the yearly mean minimum, °C per decade |
| `tmin_trend_station_ci95` | Its 95 % interval |
| `tmin_trend_model_per_decade` | Grid trend over the same years |
| `tmin_trend_model_ci95` | Its 95 % interval |
| `nights30_trend_station_per_decade` | Station trend of nights at or above 30 °C, days per decade |
| `nights30_trend_station_ci95` | Its 95 % interval |
| `nights30_trend_model_per_decade` | Grid trend over the same years |
| `nights30_trend_model_ci95` | Its 95 % interval |

### `station_bias_evening_by_month.csv`

Evening hours (18:00-23:00) where the station has an on-the-hour report with temperature, dew point and wind.

| Column | Meaning |
|---|---|
| `model` | Grid point compared |
| `month` | 1-12 |
| `evening_hours_matched` | Matched evening hours |
| `first_year` | First year with matched hours |
| `last_year` | Last year with matched hours |
| `t_bias_c` | Grid minus station temperature, °C |
| `dewpoint_bias_c` | Grid minus station dew point, °C |
| `wind_bias_ms` | Grid minus station wind speed, m/s |
| `utci_bias_c` | Grid minus station UTCI (both shade), °C |
| `pleasant_share_station` | Share of matched hours that were pleasant by the station's readings |
| `pleasant_share_model` | The same by the grid |

### `station_bias_evening_summary.csv`

Pleasant evening hours a year, station against grid, in years with 90 % or more of evening hours reported.

| Column | Meaning |
|---|---|
| `model` | Grid point compared |
| `years_used` | Years used |
| `first_year` | First year used |
| `last_year` | Last year used |
| `pleasant_evening_hours_per_year_station` | Station, scaled to a full year of evenings |
| `pleasant_evening_hours_per_year_model` | Grid, same hours |
| `trend_station_per_decade` | Station trend, hours per decade |
| `trend_station_ci95` | Its 95 % interval |
| `trend_model_per_decade` | Grid trend over the same years |
| `trend_model_ci95` | Its 95 % interval |
