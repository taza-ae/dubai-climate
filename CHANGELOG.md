# Changelog

The monthly update adds one month to the tables; those commits are not listed here.

## v1.0.4

- First release archived on Zenodo, with a DOI. No change in the data.

## v1.0.3

No change to the data. Kaggle edition: the daily table is sent unpacked as `daily.csv`, with its file and column
descriptions.

## v1.0.2

No change to the data. Kaggle file descriptions name `daily.csv`; the edition card reads without hard line breaks.

## v1.0.1

No change to the data. Shorter Kaggle subtitle and notebook tags Kaggle accepts. The `daily.csv.gz` of the first
monthly run differs from v1.0.0's build in the last rounded digit of 21 of about 127,000 rows (Linux against macOS
floating point); monthly and yearly tables are identical.

## v1.0.0

First release. ERA5 through November 2026; last complete year 2025.

- `data/`: daily, monthly and yearly tables for four ERA5 grid points over Dubai (coast, west coast, suburbs, inland)
  since January 1940; comfort by decade, month and hour; 1991-2020 normals against the last ten years; decade means;
  trends since 1950, 1979 and 1991 with 95 % intervals; comfort-threshold sensitivity.
- `checks/`: ERA5 against ERA5-Land and against the Dubai International airport station.
- `docs/`: the month-and-hour page.
- `figures/`: two plain SVG charts.
