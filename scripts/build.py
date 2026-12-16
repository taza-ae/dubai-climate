"""Build every table in data/ from the hourly values that fetch.py saved.

    python scripts/build.py --cache cache --out data

Same input, same output: the script has no randomness, and gzip files carry no time stamp.
All times in the tables are Dubai local time (UTC+4; the UAE keeps no daylight saving).
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from grid import POINTS, SST_CELL  # noqa: E402
from metrics import (EVENING_HOURS, UTCI_PLEASANT_LOW, UTCI_PLEASANT_HIGH, UTCI_THRESHOLDS,  # noqa: E402
                     derive_hourly, trend)


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


LOCAL = pd.Timedelta(hours=4)
ROUND = 2


def load(cache, domain, var):
    return pd.read_parquet(os.path.join(cache, f"{domain}__{var}.parquet"))


def last_complete_month(index_local):
    """Last calendar month whose every local hour is present."""
    nxt = index_local.max() + pd.Timedelta(hours=1)
    m = index_local.max().to_period("M")
    return m if (nxt.day == 1 and nxt.hour == 0) else m - 1


def hourly_for(cache, cell):
    era = {v: load(cache, "copernicus_era5", v)[cell] for v in
           ["temperature_2m", "dew_point_2m", "wind_u_component_10m", "wind_v_component_10m", "precipitation"]}
    df = pd.DataFrame({"t": era["temperature_2m"], "td": era["dew_point_2m"], "u": era["wind_u_component_10m"],
                       "v": era["wind_v_component_10m"], "precip": era["precipitation"]}).dropna(subset=["t", "td"])
    df.index = df.index + LOCAL
    df.index.name = "time_local"
    return derive_hourly(df)


def daily_table(h):
    h = h.copy()
    h["wb28"] = (h["tw"] >= 28).astype(int)
    h["td24"] = (h["td"] >= 24).astype(int)
    ev = h.index.hour.isin(EVENING_HOURS)
    h["ev"] = ev.astype(int)
    h["ev_utci"] = h["utci"].where(ev)
    h["ev_pleasant"] = (ev & (h["utci"] > UTCI_PLEASANT_LOW) & (h["utci"] <= UTCI_PLEASANT_HIGH)).astype(int)
    for th in UTCI_THRESHOLDS:
        h[f"ev_le{th}"] = (ev & (h["utci"] <= th)).astype(int)
    g = h.groupby(h.index.floor("D"))
    out = pd.DataFrame({
        "hours": g["t"].size(),
        "tmean_c": g["t"].mean(),
        "tmax_c": g["t"].max(),
        "tmin_c": g["t"].min(),
        "dewpoint_mean_c": g["td"].mean(),
        "rh_mean_pct": g["rh"].mean(),
        "wind_mean_ms": g["ws"].mean(),
        "wetbulb_max_c": g["tw"].max(),
        "utci_max_c": g["utci"].max(),
        "utci_min_c": g["utci"].min(),
        "precip_mm": g["precip"].sum(),
        "hours_wetbulb_ge28": g["wb28"].sum(),
        "hours_dewpoint_ge24": g["td24"].sum(),
        "evening_hours": g["ev"].sum(),
        "evening_utci_mean_c": g["ev_utci"].mean(),
        "evening_pleasant_hours": g["ev_pleasant"].sum(),
    })
    for th in UTCI_THRESHOLDS:
        out[f"evening_utci_le{th}_hours"] = g[f"ev_le{th}"].sum()
    out["cdd18"] = (out["tmean_c"] - 18).clip(lower=0)
    out["cdd24"] = (out["tmean_c"] - 24).clip(lower=0)
    out["cdd_eurostat"] = np.where(out["tmean_c"] > 24, out["tmean_c"] - 21, 0.0)
    out = out[out["hours"] == 24].drop(columns="hours")   # whole local days only
    out.index.name = "date"
    return out


COUNT_DAYS = {"days_tmin_ge20": ("tmin_c", 20), "days_tmin_ge25": ("tmin_c", 25), "days_tmin_ge28": ("tmin_c", 28),
              "days_tmin_ge30": ("tmin_c", 30), "days_tmax_ge35": ("tmax_c", 35), "days_tmax_ge40": ("tmax_c", 40),
              "days_tmax_ge45": ("tmax_c", 45), "rain_days_1mm": ("precip_mm", 1)}


def aggregate(daily, keys):
    g = daily.groupby(keys)
    out = pd.DataFrame({
        "days": g["tmean_c"].size(),
        "tmean_c": g["tmean_c"].mean(),
        "tmax_mean_c": g["tmax_c"].mean(),
        "tmin_mean_c": g["tmin_c"].mean(),
        "tmax_c": g["tmax_c"].max(),
        "tmin_c": g["tmin_c"].min(),
        "dewpoint_mean_c": g["dewpoint_mean_c"].mean(),
        "rh_mean_pct": g["rh_mean_pct"].mean(),
    })
    for name, (col, th) in COUNT_DAYS.items():
        out[name] = (daily[col] >= th).groupby([daily[k] for k in keys]).sum().astype(int)
    for col in ["hours_wetbulb_ge28", "hours_dewpoint_ge24", "evening_hours", "evening_pleasant_hours"] + \
               [f"evening_utci_le{th}_hours" for th in UTCI_THRESHOLDS]:
        out[col] = g[col].sum().astype(int)
    out["evening_pleasant_share"] = out["evening_pleasant_hours"] / out["evening_hours"]
    out["evening_utci_mean_c"] = g["evening_utci_mean_c"].mean()
    for col in ["cdd18", "cdd24", "cdd_eurostat", "precip_mm"]:
        out[col] = g[col].sum()
    return out


def decade_month_hour(h, point, end_period):
    h = h[h.index.to_period("M") <= end_period]
    df = pd.DataFrame({"decade": (h.index.year // 10) * 10, "month": h.index.month, "hour": h.index.hour,
                       "utci": h["utci"].values})
    df["pleasant"] = (df.utci > UTCI_PLEASANT_LOW) & (df.utci <= UTCI_PLEASANT_HIGH)
    for th in UTCI_THRESHOLDS:
        df[f"le{th}"] = df.utci <= th
    g = df.groupby(["decade", "month", "hour"])
    out = pd.DataFrame({"hours": g.size()})
    out["share_pleasant"] = g["pleasant"].mean()
    for th in UTCI_THRESHOLDS:
        out[f"share_utci_le{th}"] = g[f"le{th}"].mean()
    out["utci_median_c"] = g["utci"].median()
    out = out.reset_index()
    out.insert(0, "point", point)
    return out


def write_csv(df, path, gz=False):
    df = df.copy()
    for c in df.columns:
        if df[c].dtype.kind == "f":
            df[c] = df[c].round(3 if "share" in c else ROUND)
    if gz:
        df.to_csv(path, index=False, lineterminator="\n", compression={"method": "gzip", "mtime": 0})
    else:
        tmp = df.to_csv(index=False, lineterminator="\n")
        if not os.path.exists(path) or _read(path) != tmp:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(tmp)
    print(f"  {os.path.basename(path)}: {len(df):,} rows")


LABELS = {"coast": "on the coast (Downtown, Jumeirah, Deira)", "coast_west": "on the west coast (Marina, Palm)",
          "suburbs": "in the suburbs (Barsha South, JVC, Dubai Hills)", "inland": "inland (Academic City, desert edge)"}


def write_demo_json(dmh, end, path):
    """Compact data for the page in docs/: whole percentages, [decade][month*24 + hour]."""
    decades = sorted(dmh.decade.unique().tolist())
    limits = [("pleasant", "share_pleasant", "No heat stress (UTCI 9-26 °C)", "free of heat stress"),
              *[(f"le{t}", f"share_utci_le{t}", f"UTCI up to {t} °C", f"at or below UTCI {t} °C")
                for t in UTCI_THRESHOLDS if t != 26]]
    data = {}
    for p, g in dmh.groupby("point"):
        data[p] = {}
        for key, col, _, _ in limits:
            arr = []
            for d in decades:
                x = g[g.decade == d].set_index(["month", "hour"])[col]
                arr.append([int(round(100 * x.get((m, h), np.nan))) if (m, h) in x.index else None
                            for m in range(1, 13) for h in range(24)])
            data[p][key] = arr
    out = {"through": str(end), "decades": decades,
           "points": [{"point": p["point"], "label": LABELS[p["point"]]} for p in POINTS],
           "limits": [{"key": k, "label": l, "short": s} for k, _, l, s in limits], "data": data}
    txt = json.dumps(out, separators=(",", ":")) + "\n"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path) or _read(path) != txt:
        with open(path, "w", encoding="utf-8") as f:
            f.write(txt)


TREND_METRICS = [
    ("tmean_c", "Mean temperature (°C)"),
    ("tmin_mean_c", "Mean daily minimum (°C)"),
    ("days_tmin_ge30", "Nights not below 30 °C (per year)"),
    ("days_tmin_ge28", "Nights not below 28 °C (per year)"),
    ("evening_pleasant_hours", "Pleasant evening hours: 18:00-23:59 with UTCI 9-26 °C (per year)"),
    ("evening_utci_le28_hours", "Evening hours with UTCI up to 28 °C (per year)"),
    ("evening_utci_le32_hours", "Evening hours with UTCI up to 32 °C (per year)"),
    ("dewpoint_mean_c", "Mean dew point (°C)"),
    ("hours_wetbulb_ge28", "Hours with wet-bulb at or above 28 °C (per year)"),
    ("cdd18", "Cooling degree days base 18 °C (per year)"),
    ("cdd24", "Cooling degree days base 24 °C (per year)"),
]
TREND_PERIODS = [(1950, None, "since 1950 (weaker: few observations before satellites)"),
                 (1979, None, "satellite era (the period to trust)"),
                 (1991, None, "last three and a half decades")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="cache")
    ap.add_argument("--out", default="data")
    ap.add_argument("--end", default="", help="last month to include, YYYY-MM (default: last complete month)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    t = load(a.cache, "copernicus_era5", "temperature_2m")
    end = pd.Period(a.end, "M") if a.end else last_complete_month(t.dropna(how="all").index + LOCAL)
    last_year = end.year if end.month == 12 else end.year - 1
    print(f"through {end}; last complete year {last_year}")

    dailies, hourlies = [], {}
    for p in POINTS:
        h = hourly_for(a.cache, p["cell"])
        h = h[h.index.to_period("M") <= end]
        hourlies[p["point"]] = h
        d = daily_table(h)
        d.insert(0, "point", p["point"])
        dailies.append(d.reset_index())
    daily = pd.concat(dailies, ignore_index=True)
    daily["date"] = daily["date"].dt.strftime("%Y-%m-%d")
    write_csv(daily, os.path.join(a.out, "daily.csv.gz"), gz=True)

    dd = daily.copy()
    dd["year"] = dd["date"].str[:4].astype(int)
    dd["month"] = dd["date"].str[5:7].astype(int)
    monthly = aggregate(dd, ["point", "year", "month"]).reset_index()
    monthly["days_in_month"] = [pd.Period(f"{y}-{m:02d}").days_in_month for y, m in zip(monthly.year, monthly.month)]
    monthly["complete"] = (monthly["days"] == monthly["days_in_month"]).astype(int)
    monthly = monthly.drop(columns="days_in_month")

    # Sea surface temperature, sea cell off Jumeirah: one row per month, joined to every point's row.
    sst = pd.read_parquet(os.path.join(a.cache, "arco__sea_surface_temperature.parquet"))[SST_CELL["name"]]
    sst = sst[sst.index.to_period("M") <= end]
    sg = sst.groupby([sst.index.year, sst.index.month])
    sea = pd.DataFrame({"sea_temp_c": sg.mean(), "sea_temp_samples": sg.size()})
    sea.index.names = ["year", "month"]
    sea = sea.reset_index()
    monthly = monthly.merge(sea, on=["year", "month"], how="left")
    write_csv(monthly, os.path.join(a.out, "monthly.csv"))

    yearly = aggregate(dd[dd.year <= last_year], ["point", "year"]).reset_index()
    ys = sea[sea.year <= last_year].groupby("year")["sea_temp_c"].agg(["mean", "max", "size"])
    ys.columns = ["sea_temp_mean_c", "sea_temp_warmest_month_c", "sea_temp_months"]
    yearly = yearly.merge(ys.reset_index(), on="year", how="left")
    yearly["complete"] = (yearly["days"] >= 365).astype(int)
    write_csv(yearly, os.path.join(a.out, "yearly.csv"))

    dmh = pd.concat([decade_month_hour(h, k, end) for k, h in hourlies.items()], ignore_index=True)
    write_csv(dmh, os.path.join(a.out, "comfort_by_decade_month_hour.csv"))
    write_demo_json(dmh, end, os.path.join(os.path.dirname(os.path.abspath(a.out)), "docs", "comfort.json"))

    # Normals 1991-2020 against the last ten complete years, by month
    def norm(df, y0, y1):
        x = df[(df.year >= y0) & (df.year <= y1)]
        return x.groupby(["point", "month"]).mean(numeric_only=True).drop(columns=["year", "complete", "days"])
    n1 = norm(monthly, 1991, 2020).add_suffix("_1991_2020")
    n2 = norm(monthly, last_year - 9, last_year).add_suffix("_last10")
    keep = ["tmean_c", "tmax_mean_c", "tmin_mean_c", "dewpoint_mean_c", "days_tmin_ge30", "days_tmax_ge40",
            "evening_pleasant_hours", "evening_pleasant_share", "hours_wetbulb_ge28", "cdd18", "cdd24", "sea_temp_c",
            "precip_mm"]
    normals = pd.concat([n1[[k + "_1991_2020" for k in keep]], n2[[k + "_last10" for k in keep]]], axis=1)
    normals = normals[[c for k in keep for c in (k + "_1991_2020", k + "_last10")]].reset_index()
    normals.insert(2, "last10_years", f"{last_year - 9}-{last_year}")
    write_csv(normals, os.path.join(a.out, "normals.csv"))

    # Decade means of the yearly table (1940s are partly sparse: see METHOD.md)
    yc = yearly[yearly.complete == 1].copy()
    yc["decade"] = (yc.year // 10) * 10
    dec = yc.groupby(["point", "decade"]).agg(years=("year", "size"), **{m: (m, "mean") for m, _ in TREND_METRICS},
                                              sea_temp_mean_c=("sea_temp_mean_c", "mean")).reset_index()
    write_csv(dec, os.path.join(a.out, "decades.csv"))

    # Trends over decades with 95% intervals that allow for year-to-year persistence
    rows = []
    for p in POINTS:
        y = yc[yc.point == p["point"]]
        for m, label in TREND_METRICS + [("sea_temp_mean_c", "Sea surface temperature off Jumeirah (°C)")]:
            if m == "sea_temp_mean_c" and p["point"] != "coast":
                continue
            for y0, _, note in TREND_PERIODS:
                s = y[(y.year >= y0)][["year", m]].dropna()
                r = trend(s.year.values, s[m].values)
                rows.append({"point": p["point"], "metric": m, "label": label, "from_year": y0,
                             "to_year": int(s.year.max()), **r, "note": note})
    write_csv(pd.DataFrame(rows), os.path.join(a.out, "trends.csv"))

    # Threshold sensitivity: evening hours per year under each UTCI upper limit, by decade (coast point)
    sens = []
    for p in POINTS:
        y = yc[yc.point == p["point"]]
        for th in UTCI_THRESHOLDS:
            col = f"evening_utci_le{th}_hours"
            r = trend(y[y.year >= 1979].year.values, y[y.year >= 1979][col].values)
            base = y[(y.year >= 1980) & (y.year <= 1989)][col].mean()
            last = y[y.year > last_year - 10][col].mean()
            sens.append({"point": p["point"], "utci_upper_c": th, "hours_per_year_1980s": base,
                         "hours_per_year_last10": last, "change_pct": 100 * (last - base) / base,
                         "trend_1979_per_decade": r["slope_per_decade"], "trend_ci95_low": r["ci95_low"],
                         "trend_ci95_high": r["ci95_high"]})
    write_csv(pd.DataFrame(sens), os.path.join(a.out, "balcony_threshold_sensitivity.csv"))

    meta = {"through_month": str(end), "last_complete_year": last_year,
            "points": POINTS, "sea_cell": {k: SST_CELL[k] for k in ("name", "lat", "lon")},
            "evening_hours_local": EVENING_HOURS, "utci_pleasant_band_c": [UTCI_PLEASANT_LOW, UTCI_PLEASANT_HIGH]}
    txt = json.dumps(meta, indent=1, ensure_ascii=False) + "\n"
    path = os.path.join(a.out, "meta.json")
    if not os.path.exists(path) or _read(path) != txt:
        with open(path, "w", encoding="utf-8") as f:
            f.write(txt)


if __name__ == "__main__":
    main()
