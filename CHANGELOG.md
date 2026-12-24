# Changelog

The monthly update adds one month to the tables and makes a release of it; its entry here says which month.

## v1.0.5

No change to the data.

- A new month is now a release of its own, made by the monthly job right after it rebuilds the tables, so Hugging Face,
  Kaggle and the archive on Zenodo get it within a day. The same job asks for the interactive page to be rebuilt.
- Card: the sea temperature stands on the rows of every point, not of the coast only.
- The starter notebook reads the tables of the release it came with.
- Checks of the links and of the release number on every push.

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
