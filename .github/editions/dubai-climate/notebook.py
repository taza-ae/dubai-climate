# %% [markdown]
# # Dubai climate at home: starter notebook
#
# Dubai's weather as it is felt at home, every month since 1940, from the Copernicus ERA5 reanalysis, by
# [Taza](https://taza.ae/): evenings comfortable enough for a balcony, nights that never cool below 30 °C, humidity,
# cooling degree days and the sea. This notebook loads the tables, draws the balcony calendar, fits the trends with
# their uncertainty and shows how the answer moves with the comfort limit.
#
# GitHub: [taza-ae/dubai-climate](https://github.com/taza-ae/dubai-climate) ·
# Interactive page: [pick a month and an hour](https://taza-ae.github.io/dubai-climate/) ·
# Prices and rents of Dubai homes: [taza.ae](https://taza.ae/)
#
# Contains modified Copernicus Climate Change Service information 2026. Neither the European Commission nor ECMWF is
# responsible for any use that may be made of the Copernicus information or data it contains.

# %%
import glob
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RELEASE = "https://raw.githubusercontent.com/taza-ae/dubai-climate/v1.0.5/"
LOCAL = os.environ.get("DUBAI_CLIMATE_DIR", "")


def path(name, folder="data/"):
    """Kaggle input folder, a local copy of the repository, or the GitHub release."""
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True)
    if hits:
        return hits[0]
    if LOCAL:
        return os.path.join(LOCAL, folder, name)
    return RELEASE + folder + name


monthly = pd.read_csv(path("monthly.csv"))
yearly = pd.read_csv(path("yearly.csv"))
trends = pd.read_csv(path("trends.csv"))
comfort = pd.read_csv(path("comfort_by_decade_month_hour.csv"))
last = int(yearly.year.max())
print(f"{monthly.year.min()}-{monthly.year.max()}, points: {', '.join(monthly.point.unique())}")
monthly.head()

# %% [markdown]
# ## The four points
#
# ERA5's grid cells are about 28 km across. `coast` and `coast_west` are part sea; `suburbs` and `inland` are land.
# The sea keeps coastal nights warmer and days cooler, so the points are kept apart.

# %%
y79 = yearly[yearly.year >= 1979]
y79.groupby("point")[["tmax_mean_c", "tmin_mean_c", "days_tmin_ge30", "evening_pleasant_hours", "cdd18"]].mean().round(1)

# %% [markdown]
# ## The balcony calendar
#
# Share of evening hours (18:00 to midnight) with no heat stress on the Universal Thermal Climate Index (UTCI 9-26 °C),
# in the shade, coastal point. Rows are months, columns are years.

# %%
grid = (monthly[(monthly.point == "coast") & (monthly.year <= last)]
        .pivot(index="month", columns="year", values="evening_pleasant_share"))
fig, ax = plt.subplots(figsize=(14, 4.5))
im = ax.imshow(grid.values, aspect="auto", cmap="GnBu_r", vmin=0, vmax=1,
               extent=[grid.columns[0] - 0.5, grid.columns[-1] + 0.5, 12.5, 0.5])
ax.set_yticks(range(1, 13), ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
ax.axvline(1978.5, color="#f47a3c", lw=1.5)
fig.colorbar(im, ax=ax, label="share of evening hours without heat stress")
ax.set_title("Dubai coast: evenings fit for a balcony")
plt.show()

# %% [markdown]
# ## Nights that never cool below 30 °C

# %%
fig, ax = plt.subplots(figsize=(12, 4.5))
for p, c in [("coast", "#094a68"), ("suburbs", "#3d8fbf"), ("inland", "#f47a3c")]:
    s = yearly[(yearly.point == p)].set_index("year").days_tmin_ge30
    ax.plot(s.index, s.rolling(10).mean(), color=c, lw=2.5, label=f"{p}, 10-year mean")
    ax.plot(s.index, s, color=c, lw=0.6, alpha=0.5)
ax.axvline(1978.5, color="#999", ls=":")
ax.legend(frameon=False)
ax.set_ylabel("days a year with a minimum of 30 °C or more")
plt.show()

# %% [markdown]
# ## Trends per decade, with their uncertainty
#
# The 95 % intervals allow for one year resembling the next. Use the rows from 1979: before satellites ERA5 had far
# fewer observations over the Gulf.

# %%
show = ["tmin_mean_c", "days_tmin_ge30", "evening_pleasant_hours", "cdd18", "sea_temp_mean_c"]
t = trends[(trends.from_year == 1979) & trends.metric.isin(show)]
t.pivot_table(index="metric", columns="point", values="slope_per_decade").round(2)

# %%
t[t.point == "coast"][["label", "slope_per_decade", "ci95_low", "ci95_high", "n_effective"]].round(2)

# %% [markdown]
# ## Does the comfort limit change the answer?
#
# The same count with upper UTCI limits from 24 to 32 °C. The number of hours moves; the loss does not go away.

# %%
cols = [f"evening_utci_le{x}_hours" for x in (24, 26, 28, 30, 32)]
c = yearly[yearly.point == "coast"]
a = c[(c.year >= 1980) & (c.year <= 1989)][cols].mean()
b = c[(c.year > last - 10)][cols].mean()
pd.DataFrame({"1980s": a, f"{last - 9}-{last}": b, "change %": 100 * (b / a - 1)}).round(1)

# %% [markdown]
# ## One month, one hour, every decade
#
# The table behind the interactive page. November at 20:00 on the coast:

# %%
q = comfort[(comfort.point == "coast") & (comfort.month == 11) & (comfort.hour == 20)]
ax = (100 * q.set_index("decade").share_pleasant).plot.bar(color="#094a68", figsize=(9, 3.5))
ax.set_ylabel("% of hours without heat stress")
ax.set_title("November, 20:00, coastal Dubai")
plt.show()

# %% [markdown]
# ## Cooling degree days
#
# Base 18 °C and 24 °C, from the mean of 24 hourly temperatures. See `DATA.md` for how to join them to energy models.

# %%
cdd = yearly.pivot(index="year", columns="point", values="cdd24")
cdd.rolling(10).mean().plot(figsize=(10, 4), title="Cooling degree days, base 24 °C, 10-year mean")
plt.show()

# %% [markdown]
# Source: Taza (https://taza.ae), dubai-climate. Data, pictures and text CC BY 4.0. Method and limits:
# [METHOD.md](https://github.com/taza-ae/dubai-climate/blob/main/METHOD.md).
