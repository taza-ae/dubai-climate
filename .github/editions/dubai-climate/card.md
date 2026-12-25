<!--hf-->
<p align="center"><a href="https://github.com/taza-ae/dubai-climate"><img src="img/cover.png" alt="Dubai climate at home: balcony evenings, hot nights, humidity, cooling degree days and sea temperature since 1940. By Taza." width="100%"></a></p>

[![DOI](https://zenodo.org/badge/DOI/{{DOI}}.svg)](https://doi.org/{{DOI}})
<!--/hf-->

# Dubai climate at home, month by month since 1940

Dubai's weather as it is felt at home: how many evenings are cool enough to sit on a balcony, how many nights never drop below 30 °C, how humid the air is, how much cooling a home needs, and how warm the sea is. Every month since {{FIRST:data/monthly.csv:year}}, for the coast, the suburbs and inland, from the ERA5 reanalysis of the Copernicus Climate Change Service.

**On Dubai's coast, nights that stay at or above 30 °C rose from 39 a year in the 1980s to 89 a year in 2016-2025, and evening hours comfortable enough to sit outside fell from 1,042 to 930 a year** (ERA5, coastal grid point). The Dubai International airport station shows a steeper rise, so these figures are on the low side.

**[Map of Dubai home prices and rents](https://taza.ae/)** · [GitHub]({{GITHUB_URL}}) (scripts that rebuild everything) · [Pick a month and an hour](https://taza-ae.github.io/dubai-climate/) ·
[DOI {{DOI}}](https://doi.org/{{DOI}}) ·
<!--hf-->[Kaggle edition](https://www.kaggle.com/datasets/{{KAGGLE_ID}}/dubai-climate)<!--/hf--><!--kaggle-->[Hugging Face edition](https://huggingface.co/datasets/{{HF_ID}}/dubai-climate)<!--/kaggle-->

<!--hf-->
<p align="center"><img src="img/balcony-calendar.png" alt="A calendar of years by months since 1940, each cell coloured by the share of evening hours without heat stress on Dubai's coast. April, May, October and November grow darker after 2000." width="100%"></p>
<!--/hf-->

## This edition

Synced from [GitHub]({{RELEASE_URL}}) ({{REF}}); what changed in each release is in `CHANGELOG.md`. {{ROWS:data/monthly.csv}} monthly rows, {{ROWS:data/yearly.csv}} yearly rows, and a daily table of about 127,000 rows, for four grid points. The GitHub copy is refreshed every month; this edition moves with each release.

## Files

| File | What it holds |
|---|---|
| `monthly.csv` | One row per point and month: temperature, dew point, humidity, hot nights at 20, 25, 28 and 30 °C, hot days, wet-bulb and dew-point hours, pleasant evening hours under five comfort limits, cooling degree days (base 18 °C, 24 °C, Eurostat), rain, sea temperature |
| `yearly.csv` | The same per complete year |
| <!--hf-->`daily.csv.gz`<!--/hf--><!--kaggle-->`daily.csv`<!--/kaggle--> | The same per day |
| `comfort_by_decade_month_hour.csv` | Share of comfortable hours for every decade, month and clock hour |
| `normals.csv`, `decades.csv` | 1991-2020 normals beside the last ten years; decade means |
| `trends.csv` | Trends per decade since 1950, 1979 and 1991, with 95 % intervals |
| `balcony_threshold_sensitivity.csv` | How the evening answer moves with the comfort limit |
| `grid_cells_compared.csv`, `station_bias_*.csv` | Coast against inland, ERA5 against ERA5-Land, and the grid against the airport station |
| `DATA.md` | Every column of every file |
| `METHOD.md` | How it is made, and its limits |

The four points are ERA5 grid cells about 28 km across:

| `point` | Covers | Land share of the cell |
|---|---|---:|
| `coast` | Downtown, Business Bay, Jumeirah, Deira, the airport | 42 % |
| `coast_west` | Dubai Marina, JLT, Palm Jumeirah, Jebel Ali | 48 % |
| `suburbs` | Al Barsha South, Dubai Hills, JVC, Motor City | 86 % |
| `inland` | Academic City, desert edge | 100 % |

Main columns: `days_tmin_ge30` (days whose minimum stays at or above 30 °C), `evening_pleasant_hours` (hours from 18:00 to midnight local time with UTCI 9-26 °C, no thermal stress, in the shade), `evening_pleasant_share`, `cdd18` (cooling degree days, base 18 °C, from the mean of 24 hourly values), `sea_temp_c` (ERA5 sea surface temperature off Jumeirah, the same value on every point's rows). Every other column is in `DATA.md`.

## Load it

<!--hf-->
```python
from datasets import load_dataset

monthly = load_dataset("{{HF_ID}}/dubai-climate", "monthly", split="train").to_pandas()
coast = monthly[monthly.point == "coast"]
coast.pivot(index="year", columns="month", values="evening_pleasant_share").loc[2016:].round(2)
```

Or with pandas only: `pd.read_csv("hf://datasets/{{HF_ID}}/dubai-climate/data/monthly.csv")`. Tables (configs): `monthly` (default), `yearly`, `daily`, `comfort_by_decade_month_hour`, `trends`.
<!--/hf-->
<!--kaggle-->
```python
import pandas as pd
monthly = pd.read_csv("/kaggle/input/dubai-climate/monthly.csv")
coast = monthly[monthly.point == "coast"]
coast.pivot(index="year", columns="month", values="evening_pleasant_share").loc[2016:].round(2)
```

A starter notebook with charts (pandas and matplotlib only) is in the **Code** tab. Outside Kaggle: `kagglehub.dataset_download("{{KAGGLE_ID}}/dubai-climate")`.
<!--/kaggle-->

## How it is made

Hourly ERA5 values (temperature, dew point, wind, rain) are read for four grid points from Open-Meteo's open copy on AWS, every hour since 1940; sea temperature comes from Google's ARCO-ERA5 copy. "Comfortable" uses a published measure, the Universal Thermal Climate Index (UTCI): 9 to 26 °C is "no thermal stress". The answer is also given for limits of 24, 28, 30 and 32 °C. Trends are fitted per decade with 95 % intervals that allow for one year resembling the next. Every point is compared with ERA5-Land and with the Dubai International airport station, and the differences are published.

Limits, in short: a grid cell is not a street and does not model the city's own heat; ERA5 counts fewer hot nights than the airport station and shows half its trend; before 1979 the record is weaker, so read trends from 1979; the comfort measure assumes shade. All limits are in `METHOD.md`.

## Licence

- **Tables, pictures and text** are made by Taza and released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): free to reuse, commercial use included, with credit.
- They contain modified Copernicus Climate Change Service information 2026. Neither the European Commission nor ECMWF is responsible for any use that may be made of the Copernicus information or data it contains. ERA5 is read from Open-Meteo's open copy on AWS (CC BY 4.0).
- The code on GitHub is MIT.

Credit line: `{{CREDIT}}`

To cite: Taza, "Dubai climate at home: balcony evenings, hot nights, humidity, cooling degree days and sea temperature since 1940",
{{GITHUB_URL}}, doi:{{DOI}}.

```bibtex
@misc{taza_dubai_climate,
  author       = {{Taza}},
  title        = {Dubai climate at home: balcony evenings, hot nights, humidity, cooling degree days and sea temperature since 1940},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/dubai-climate}},
  doi          = {{{DOI}}},
  note         = {Source: Taza (https://taza.ae), dubai-climate}
}
```

## ملخص بالعربية

بيانات مفتوحة عن مناخ دبي كما يُعاش في البيت، شهرًا بشهر منذ عام 1940: أمسيات تصلح للجلوس على الشرفة، وليالٍ لا تنخفض فيها الحرارة عن 30 درجة مئوية، والرطوبة، ودرجات أيام التبريد، وحرارة البحر. على ساحل دبي ارتفع عدد الليالي التي تبقى فيها الحرارة عند 30 درجة أو أكثر من 39 ليلة في السنة في الثمانينيات إلى 89 ليلة في السنوات 2016-2025، وتراجعت ساعات المساء المريحة من 1042 إلى 930 ساعة في السنة. *(ترجمة آلية لم يراجعها بعد متحدث أصلي باللغة العربية.)*

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/)**
