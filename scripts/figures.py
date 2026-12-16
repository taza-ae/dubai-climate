"""Draw the README pictures (img/, Taza palette, light and dark) and the plain encyclopaedia charts (figures/).

    python scripts/figures.py --data data
"""
import argparse
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

NAVY, NAVY2, MINT, CREAM, ORANGE = "#102a52", "#094a68", "#7fd6c2", "#fbf6ea", "#f47a3c"
RAMP = LinearSegmentedColormap.from_list("taza", [(0, "#0c2346"), (0.25, "#1d4f8c"), (0.5, "#3d8fbf"),
                                                  (0.75, MINT), (1, "#eaf8f2")])
THEMES = {
    "light": {"bg": CREAM, "fg": "#14213d", "muted": "#5b6b7f", "grid": "#e6dfcf", "accent": NAVY2},
    "dark": {"bg": "#0b1d3a", "fg": "#f3f6f8", "muted": "#a9bccb", "grid": "#1e3456", "accent": MINT},
}
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
CREDIT = "taza.ae · Source: Taza (https://taza.ae), dubai-climate · ERA5, Copernicus Climate Change Service"
plt.rcParams.update({"font.family": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
                     "svg.fonttype": "none", "svg.hashsalt": "taza", "path.simplify": False})


def save(fig, path, **kw):
    meta = {"Software": None} if path.endswith(".png") else {"Date": None, "Creator": None}
    fig.savefig(path, metadata=meta, **kw)
    plt.close(fig)
    print("  " + path)


def calendar(monthly, last_year, theme, path):
    th = THEMES[theme]
    m = monthly[(monthly.point == "coast") & (monthly.year <= last_year)]
    grid = m.pivot(index="month", columns="year", values="evening_pleasant_share")
    years = grid.columns.values
    fig = plt.figure(figsize=(16, 7.2), dpi=150, facecolor=th["bg"])
    ax = fig.add_axes([0.065, 0.2, 0.86, 0.56], facecolor=th["bg"])
    ax.imshow(grid.values, aspect="auto", cmap=RAMP, vmin=0, vmax=1, interpolation="nearest",
              extent=[years[0] - 0.5, years[-1] + 0.5, 12.5, 0.5])
    for y in years:   # thin gaps between cells
        ax.axvline(y + 0.5, color=th["bg"], lw=0.6)
    for k in range(1, 12):
        ax.axhline(k + 0.5, color=th["bg"], lw=1.2)
    ax.set_yticks(range(1, 13), MONTHS, color=th["muted"], fontsize=12)
    ticks = [y for y in years if y % 10 == 0]
    ax.set_xticks(ticks, [str(t) for t in ticks], color=th["muted"], fontsize=12)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.axvline(1978.5, color=ORANGE, lw=1.6)
    ax.text(1978.8, 0.25, "satellite era from 1979: trends are firmer", color=ORANGE, fontsize=11, va="bottom")
    fig.text(0.065, 0.9, "Dubai evenings fit for a balcony, every month since 1940", color=th["fg"], fontsize=24,
             weight="bold", family="Arial")
    fig.text(0.065, 0.845, "Share of evening hours (18:00 to midnight) with no heat stress on the Universal Thermal "
             "Climate Index (UTCI 9-26 °C), in the shade. Coastal Dubai, ERA5.", color=th["muted"], fontsize=13)
    cax = fig.add_axes([0.065, 0.085, 0.25, 0.03])
    cb = fig.colorbar(plt.cm.ScalarMappable(cmap=RAMP, norm=plt.Normalize(0, 1)), cax=cax, orientation="horizontal")
    cb.set_ticks([0, 0.5, 1], labels=["no pleasant evenings", "half", "every evening"])
    cb.ax.tick_params(colors=th["muted"], labelsize=11, length=0)
    labs = cb.ax.get_xticklabels()
    labs[0].set_ha("left")
    labs[-1].set_ha("right")
    cb.outline.set_visible(False)
    fig.text(0.935, 0.045, CREDIT, color=th["muted"], fontsize=10, ha="right")
    save(fig, path, facecolor=th["bg"])


def hot_nights(yearly, last_year, theme, path):
    th = THEMES[theme]
    fig = plt.figure(figsize=(16, 7.2), dpi=150, facecolor=th["bg"])
    ax = fig.add_axes([0.065, 0.14, 0.86, 0.6], facecolor=th["bg"])
    c = yearly[(yearly.point == "coast") & (yearly.year <= last_year)]
    i = yearly[(yearly.point == "inland") & (yearly.year <= last_year)]
    ax.bar(c.year, c.days_tmin_ge30, color=th["accent"], width=0.75, label="Coastal cell, each year")
    ax.plot(c.year, c.days_tmin_ge30.rolling(10).mean(), color=ORANGE, lw=3, label="Coastal cell, 10-year mean")
    ax.plot(i.year, i.days_tmin_ge30.rolling(10).mean(), color=th["muted"], lw=2, ls="--",
            label="Inland cell, 10-year mean")
    ax.axvline(1978.5, color=th["muted"], lw=0.8, ls=":")
    ax.set_xlim(1939, last_year + 1)
    ax.grid(axis="y", color=th["grid"], lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=th["muted"], labelsize=12, length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    leg = ax.legend(loc="upper left", frameon=False, fontsize=12)
    for t in leg.get_texts():
        t.set_color(th["fg"])
    fig.text(0.065, 0.88, "Nights that never cool below 30 °C", color=th["fg"], fontsize=24, weight="bold", family="Arial")
    fig.text(0.065, 0.825, "Days a year whose lowest temperature stays at or above 30 °C. ERA5 grid cells over Dubai; "
             "the airport station counts more, see the check.", color=th["muted"], fontsize=13)
    fig.text(0.935, 0.04, CREDIT, color=th["muted"], fontsize=10, ha="right")
    save(fig, path, facecolor=th["bg"])


def thresholds(sens, last_year, theme, path):
    th = THEMES[theme]
    s = sens[sens.point == "coast"].sort_values("utci_upper_c")
    fig = plt.figure(figsize=(16, 7.2), dpi=150, facecolor=th["bg"])
    ax = fig.add_axes([0.065, 0.14, 0.86, 0.6], facecolor=th["bg"])
    x = np.arange(len(s))
    ax.bar(x - 0.2, s.hours_per_year_1980s, 0.38, color=th["muted"], label="1980-1989")
    ax.bar(x + 0.2, s.hours_per_year_last10, 0.38, color=ORANGE, label=f"{last_year - 9}-{last_year}")
    for k, (_, r) in enumerate(s.iterrows()):
        ax.text(k + 0.2, r.hours_per_year_last10 + 25, f"{r.change_pct:+.0f}%", ha="center", color=th["fg"],
                fontsize=13, weight="bold", family="Arial")
    ax.set_xticks(x, [f"UTCI up to {t} °C" for t in s.utci_upper_c], color=th["muted"], fontsize=12)
    ax.grid(axis="y", color=th["grid"], lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=th["muted"], labelsize=12, length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    leg = ax.legend(loc="upper left", frameon=False, fontsize=12)
    for t in leg.get_texts():
        t.set_color(th["fg"])
    fig.text(0.065, 0.88, "Where you draw the line moves the count, not the direction", color=th["fg"], fontsize=24,
             weight="bold", family="Arial")
    fig.text(0.065, 0.825, "Evening hours a year (18:00 to midnight) under each comfort limit. 26 °C is the top of "
             "'no thermal stress' on the UTCI scale. Coastal Dubai, ERA5.", color=th["muted"], fontsize=13)
    fig.text(0.935, 0.04, CREDIT, color=th["muted"], fontsize=10, ha="right")
    save(fig, path, facecolor=th["bg"])


def plain_svgs(monthly, yearly, last_year, out):
    """Unbranded charts for Wikipedia, Commons and newsrooms."""
    c = yearly[(yearly.point == "coast") & (yearly.year <= last_year)]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.bar(c.year, c.days_tmin_ge30, color="#4a90c8", width=0.8, label="Each year")
    ax.plot(c.year, c.days_tmin_ge30.rolling(10).mean(), color="#202122", lw=2, label="10-year running mean")
    ax.set_title(f"Dubai: days with a minimum temperature of 30 °C or more, 1940-{last_year}", fontsize=12)
    ax.set_ylabel("days per year")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.text(0.01, 0.01, "Data: ERA5 reanalysis (Copernicus Climate Change Service), grid point 25.25° N 55.25° E. "
             "Values before 1979 are less certain.", fontsize=7.5, color="#54595d")
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    save(fig, os.path.join(out, f"Dubai_nights_above_30C_1940-{last_year}.svg"))

    m = monthly[(monthly.point == "coast") & monthly.complete.astype(bool)]
    a = m[(m.year >= 1980) & (m.year <= 1989)].groupby("month").evening_pleasant_share.mean()
    b = m[(m.year > last_year - 10) & (m.year <= last_year)].groupby("month").evening_pleasant_share.mean()
    fig, ax = plt.subplots(figsize=(9, 4.6))
    x = np.arange(12)
    ax.bar(x - 0.2, 100 * a.values, 0.38, color="#a2a9b1", label="1980-1989")
    ax.bar(x + 0.2, 100 * b.values, 0.38, color="#f47230", label=f"{last_year - 9}-{last_year}")
    ax.set_xticks(x, MONTHS)
    ax.set_ylabel("% of evening hours")
    ax.set_title("Dubai: evening hours without heat stress (UTCI 9-26 °C), by month", fontsize=12)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.text(0.01, 0.01, "Evening = 18:00 to midnight local time; shade assumed. Data: ERA5 reanalysis (Copernicus "
             "Climate Change Service), grid point 25.25° N 55.25° E.", fontsize=7.5, color="#54595d")
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    save(fig, os.path.join(out, "Dubai_comfortable_evenings_by_month.svg"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data")
    ap.add_argument("--img", default="img")
    ap.add_argument("--figures", default="figures")
    a = ap.parse_args()
    meta = json.load(open(os.path.join(a.data, "meta.json")))
    last = meta["last_complete_year"]
    monthly = pd.read_csv(os.path.join(a.data, "monthly.csv"))
    yearly = pd.read_csv(os.path.join(a.data, "yearly.csv"))
    sens = pd.read_csv(os.path.join(a.data, "balcony_threshold_sensitivity.csv"))
    os.makedirs(a.img, exist_ok=True)
    os.makedirs(a.figures, exist_ok=True)
    for theme in THEMES:
        sfx = "" if theme == "light" else "-dark"
        calendar(monthly, last, theme, os.path.join(a.img, f"balcony-calendar{sfx}.png"))
        hot_nights(yearly, last, theme, os.path.join(a.img, f"hot-nights{sfx}.png"))
        thresholds(sens, last, theme, os.path.join(a.img, f"thresholds{sfx}.png"))
    plain_svgs(monthly, yearly, last, a.figures)


if __name__ == "__main__":
    main()
