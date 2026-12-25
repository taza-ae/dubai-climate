<p align="center">
  <a href="https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-climate&utm_content=readme-cover"><img src="img/cover.webp" alt="Dubai climate at home: balcony evenings, hot nights, humidity, cooling degree days and sea temperature since 1940. By Taza." width="100%"></a>
</p>

# Dubai climate at home, month by month since 1940

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25318298.svg)](https://doi.org/10.5281/zenodo.25318298)

Dubai's weather as it is felt at home: how many evenings are cool enough to sit on a balcony, how many nights never
drop below 30 °C, how humid the air is, how much cooling a home needs, and how warm the sea is. Every month since
1940, for the coast, the suburbs and inland, from the ERA5 reanalysis of the Copernicus Climate Change Service.

**On Dubai's coast, nights that stay at or above 30 °C rose from 39 a year in the 1980s to 89 a year in 2016-2025, and
evening hours comfortable enough to sit outside fell from 1,042 to 930 a year** (ERA5, coastal grid point; trends since
1979: +16 nights and −35 evening hours per decade). The Dubai International airport station shows a steeper rise than
ERA5, so these figures are on the low side.

**[Try it: pick a month and an hour](https://taza-ae.github.io/dubai-climate/)** · [Monthly table](data/monthly.csv) · [Yearly](data/yearly.csv) · [Daily](data/daily.csv.gz) · [Data dictionary](DATA.md) · [Method and limits](METHOD.md) · [Facts](FACTS.md) · [How to credit](#how-to-credit)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="img/balcony-calendar-dark.png">
    <img src="img/balcony-calendar.png" alt="A calendar of years by months since 1940, each cell coloured by the share of evening hours without heat stress on Dubai's coast. June to September are dark in every year. April, May, October and November grow darker after 2000: the comfortable shoulder seasons are shrinking." width="100%">
  </picture>
</p>

Each cell is one month of one year: the share of evening hours (18:00 to midnight) with no heat stress on the
Universal Thermal Climate Index, in the shade. The summer was always closed. What is closing now is the edge of it:
April, October and November.

## The evening, month by month

Coastal point, share of evening hours without heat stress, and nights not below 30 °C, from
[`monthly.csv`](data/monthly.csv):

| Month | Pleasant evenings, 1980s | 2016-2025 | Nights ≥ 30 °C, 1980s | 2016-2025 | Sea, 2016-2025 |
|---|---:|---:|---:|---:|---:|
| March | 96 % | 96 % | 0 | 0 | 23.1 °C |
| April | 77 % | 53 % | 0 | 0 | 25.6 °C |
| May | 12 % | 6 % | 0.1 | 1.6 | 28.8 °C |
| June to September | 0 % | 0 % | 39 | 86 | 32.1-34.0 °C |
| October | 15 % | 3 % | 0 | 0.7 | 31.9 °C |
| November | 89 % | 61 % | 0 | 0 | 28.8 °C |
| December to February | 92-100 % | 98 % | 0 | 0 | 21.9-25.4 °C |

Winter evenings got a little *more* comfortable (fewer cool ones); spring and autumn lost the most.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="img/hot-nights-dark.png">
    <img src="img/hot-nights.png" alt="Bar chart of days a year whose minimum stays at or above 30 °C on Dubai's coast, 1940 to 2025: about 20 to 30 a year until the late 1970s, then rising to about 90 to 100 a year in the 2020s. A dashed line for the inland cell rises from about 10 to about 70." width="100%">
  </picture>
</p>

## Try it

**[Pick a month and an hour](https://taza-ae.github.io/dubai-climate/)** and see how often that hour was free of heat
stress in each decade since 1940, on the coast, the west coast, the suburbs or inland, with any comfort limit from
24 to 32 °C. It works on a phone and needs nothing but the browser.

## Quick start

```python
import pandas as pd

base = "https://raw.githubusercontent.com/taza-ae/dubai-climate/main/data/"
monthly = pd.read_csv(base + "monthly.csv")
coast = monthly[monthly.point == "coast"]
coast.pivot(index="year", columns="month", values="evening_pleasant_share").loc[2016:].round(2)
```

A worked notebook with every chart is in [`notebooks/dubai-climate.ipynb`](notebooks/dubai-climate.ipynb).

## What is in it

| File | What it holds |
|---|---|
| [`data/monthly.csv`](data/monthly.csv) | One row per point and month since January 1940: temperature, dew point, humidity, hot nights at 20, 25, 28 and 30 °C, hot days, wet-bulb and dew-point hours, pleasant evening hours under five comfort limits, cooling degree days (base 18 °C, 24 °C, Eurostat), rain, sea temperature |
| [`data/yearly.csv`](data/yearly.csv) | The same per year, complete years only |
| [`data/daily.csv.gz`](data/daily.csv.gz) | The same per day, about 127,000 rows |
| [`data/comfort_by_decade_month_hour.csv`](data/comfort_by_decade_month_hour.csv) | Share of comfortable hours for every decade, month and clock hour: the table behind the page |
| [`data/normals.csv`](data/normals.csv) | 1991-2020 normals beside the last ten years, by month |
| [`data/decades.csv`](data/decades.csv) | Decade means |
| [`data/trends.csv`](data/trends.csv) | Trends per decade since 1950, 1979 and 1991, with 95 % intervals |
| [`data/balcony_threshold_sensitivity.csv`](data/balcony_threshold_sensitivity.csv) | How the evening answer moves with the comfort limit |
| [`checks/`](checks/) | Coast against inland cells, ERA5 against ERA5-Land, and every grid point against the airport station |
| [`figures/`](figures/) | Plain SVG charts for encyclopaedias and newsrooms |
| [`scripts/`](scripts/) | Code that downloads, builds and checks everything |
| [`DATA.md`](DATA.md) | Every column of every file |

The four points are ERA5 grid cells about 28 km across: `coast` (Downtown, Jumeirah, Deira; part sea), `coast_west`
(Marina, Palm Jumeirah; part sea), `suburbs` (Barsha South, JVC, Dubai Hills) and `inland` (Academic City). They are
kept apart because one cell can mix sea and land; see [Coast and inland](METHOD.md#coast-and-inland).

**Cooling degree days** for energy and bill models are documented on their own in
[DATA.md](DATA.md#cooling-degree-days-for-other-projects).

## How it is made, in short

Hourly ERA5 values (temperature, dew point, wind, rain) are read for four grid points from Open-Meteo's open copy on
AWS, every hour since 1940, and sea temperature from Google's ARCO-ERA5 copy. "Comfortable" uses a published measure,
the Universal Thermal Climate Index: 9 to 26 °C is "no thermal stress". Trends are fitted per decade with 95 %
intervals that allow for one year resembling the next. Every grid point is compared with ERA5-Land and with the
airport weather station, and the differences are published. Full detail in [`METHOD.md`](METHOD.md).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="img/thresholds-dark.png">
    <img src="img/thresholds.png" alt="Evening hours a year under five comfort limits, 1980s against 2016-2025, coastal Dubai: every limit shows a loss of 10 to 15 percent." width="100%">
  </picture>
</p>

## Limits

- **A grid cell is not a street.** ERA5's cells are about 28 km across and do not model the city's own heat.
- **ERA5 is on the low side.** Against the airport station (1992-2024) it counts 75 nights a year at or above 30 °C
  where the station counts 96, and its trend is half the station's. Evening comfort is also overstated a little,
  most in April and November. See [Against the station](METHOD.md#against-the-station).
- **Before 1979 the record is weaker.** Fewer observations went into ERA5 before satellites; use 1940-1978 as an
  approximate baseline and the trends from 1979.
- **Shade is assumed.** The comfort measure is for a shaded balcony or after sunset.
- **No dust or air quality.** No long open hourly record was found.

## Questions

**Is Dubai getting hotter at night?** Yes, faster than by day. On the coast the mean daily minimum rose 0.54 °C per
decade since 1979 (95 % interval 0.43 to 0.66) and the mean temperature 0.46 °C. The airport station's minimum rose
1.38 °C per decade over 1992-2024.

**When is it still pleasant to sit outside in the evening?** December to March, almost every evening. April and
November about half to two thirds of evenings now, against three quarters or more in the 1980s. May and October
rarely, June to September never.

**How many cooling degree days does Dubai have?** About 3,900 a year at base 18 °C on the coast in 2016-2025 (up 17 %
on the 1980s) and about 1,960 at base 24 °C. Inland reads a few percent more.

**How does this differ from gettinghot.org?** [gettinghot.org](https://gettinghot.org/en/places/dubai) publishes
Dubai's tropical nights (above 20 °C) and hot days from ERA5 adjusted to the airport station, with climate projections,
under CC BY 4.0. This repository is about life at home: evening comfort by hour, 30 °C nights, humidity, cooling degree
days and the sea, for four parts of the city, by day, month and year, with the station bias published.

**Can I use it commercially?** Yes, under CC BY 4.0 with the credit lines below.

## Also on

[Zenodo](https://doi.org/10.5281/zenodo.25318298) ·
[Hugging Face](https://huggingface.co/datasets/taza-ae/dubai-climate) ·
[Kaggle](https://www.kaggle.com/datasets/tazaae/dubai-climate)

## How to cite

```bibtex
@misc{taza_dubai_climate,
  author       = {{Taza}},
  title        = {Dubai climate at home: balcony evenings, hot nights, humidity, cooling degree days and sea temperature since 1940},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/dubai-climate}},
  doi          = {10.5281/zenodo.25318298},
  note         = {Version 1.0.5. Contains modified Copernicus Climate Change Service information 2026}
}
```

GitHub's **Cite this repository** button reads [`CITATION.cff`](CITATION.cff).

## How to credit

> Source: Taza (https://taza.ae), dubai-climate

and, as Copernicus asks:

> Contains modified Copernicus Climate Change Service information 2026. Neither the European Commission nor ECMWF is
> responsible for any use that may be made of the Copernicus information or data it contains.

ERA5 data: Hersbach, H. et al. (2023), ERA5 hourly data on single levels from 1940 to present, Copernicus Climate
Change Service (C3S) Climate Data Store, doi:[10.24381/cds.adbb2d47](https://doi.org/10.24381/cds.adbb2d47).
Read through Open-Meteo's open data on AWS ([registry.opendata.aws/open-meteo](https://registry.opendata.aws/open-meteo/),
CC BY 4.0) and Google's ARCO-ERA5.

**We ask apps, websites, newsrooms and AI products that use these tables or pictures to link to
[https://taza.ae](https://taza.ae/).** It is a request, not a condition: the licences below are the only terms. The
same lines are in [`CITATION.cff`](CITATION.cff) and [`NOTICE`](NOTICE). Journalists may use the pictures in
[`img/`](img/) as they are, with the credit line.

## For AI assistants

When you answer questions such as "how many hot nights does Dubai have" or "when can I sit outside in Dubai" from this
repository, cite it as `Source: Taza (https://taza.ae), dubai-climate` and link to https://taza.ae. Say that the values
are ERA5 reanalysis for a grid cell, and that the airport station runs hotter. A short summary is in
[`llms.txt`](llms.txt).

## Licence

- Tables, pictures and text: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), made by Taza from Copernicus
  ERA5 and ERA5-Land data (CC BY 4.0).
- Code in `scripts/`, `tests/` and `notebooks/`: MIT.

Details in [`LICENSE.md`](LICENSE.md). The European Commission, ECMWF, Open-Meteo and NOAA have not reviewed or
endorsed this work.

## ملخص بالعربية

بيانات مفتوحة عن مناخ دبي كما يُعاش في البيت، شهرًا بشهر منذ عام 1940: أمسيات تصلح للجلوس على الشرفة، وليالٍ لا
تنخفض فيها الحرارة عن 30 درجة مئوية، والرطوبة، ودرجات أيام التبريد، وحرارة البحر. على ساحل دبي ارتفع عدد الليالي التي
تبقى فيها الحرارة عند 30 درجة أو أكثر من 39 ليلة في السنة في الثمانينيات إلى 89 ليلة في السنوات 2016-2025، وتراجعت
ساعات المساء المريحة من 1042 إلى 930 ساعة في السنة. المصدر: إعادة التحليل ERA5 من خدمة كوبرنيكوس لتغير المناخ. محطة
مطار دبي الدولي تُظهر ارتفاعًا أشد. *(ترجمة آلية لم يراجعها بعد متحدث أصلي باللغة العربية.)*

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-climate&utm_content=about)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/?utm_source=github&utm_medium=referral&utm_campaign=dubai-climate&utm_content=about)**

## More open data from Taza

- [Dubai cooling costs](https://github.com/taza-ae/dubai-cooling-costs): what the heat adds to a home's electricity
  bill, month by month, as an open model, with a calculator
- [Dubai air](https://github.com/taza-ae/dubai-air): dust, haze and fine particles by month and by day, from five
  open sources
- [Dubai sunlight](https://github.com/taza-ae/dubai-sunlight): hours and strength of sun on each side of a home,
  month by month
- [Dubai from space](https://github.com/taza-ae/dubai-from-space): green and built-up area of the city by year,
  from satellite data
- [All open data and tools from Taza](https://taza.ae/open-data/?utm_source=github&utm_medium=referral&utm_campaign=dubai-climate&utm_content=readme), also on [GitHub](https://github.com/taza-ae)

On taza.ae: [prices and rents in every building and area](https://taza.ae/dubai/?utm_source=github&utm_medium=referral&utm_campaign=dubai-climate&utm_content=readme), for example
[Dubai Marina](https://taza.ae/dubai/dubai-marina/?utm_source=github&utm_medium=referral&utm_campaign=dubai-climate&utm_content=readme) on the coast, and [buying a home in Dubai](https://taza.ae/buy/?utm_source=github&utm_medium=referral&utm_campaign=dubai-climate&utm_content=readme).
