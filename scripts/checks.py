"""Two checks on the grid values, written to checks/:

1. Coast against inland: each ERA5 cell against ERA5-Land (0.1 degree, land cells only), and the ERA5 cells against
   each other. Shows how much a part-sea cell cools the numbers.
2. Against the weather station at Dubai International airport (OMDB, WMO 41194), 1983 to the station's last report:
   NOAA GHCN-Daily for daily maximum and minimum, NOAA Global Hourly (ISD) for evening temperature, dew point, wind
   and the pleasant-evening count.

Station values are used only to compute differences. No station series is republished here: only biases, counts of
matched days and hours, and trend comparisons.

    python scripts/checks.py --cache cache --station station --out checks
    (fetch the station files first with: python scripts/checks.py --download --station station)
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from grid import LAND_POINTS, POINTS  # noqa: E402
from metrics import (EVENING_HOURS, UTCI_PLEASANT_HIGH, UTCI_PLEASANT_LOW, derive_hourly,  # noqa: E402
                     relative_humidity, trend, utci_shade)

GHCN = "https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/access/AEM00041194.csv"
ISD = "https://noaa-global-hourly-pds.s3.amazonaws.com/{year}/41194099999.csv"

def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


LOCAL = pd.Timedelta(hours=4)
STATION_CELL_ERA5 = "coast"                 # ERA5 cell 25.25N 55.25E holds the airport (25.255N 55.364E)
STATION_CELL_LAND = "25.30N_55.40E"         # nearest ERA5-Land cell to the airport


def download(folder):
    import requests
    os.makedirs(folder, exist_ok=True)
    r = requests.get(GHCN, timeout=120)
    r.raise_for_status()
    open(os.path.join(folder, "ghcnd_AEM00041194.csv"), "wb").write(r.content)
    for y in range(1983, pd.Timestamp.today().year + 1):
        r = requests.get(ISD.format(year=y), timeout=120)
        if r.status_code == 200:
            open(os.path.join(folder, f"isd_{y}.csv"), "wb").write(r.content)


def write(df, path):
    df = df.copy()
    for c in df.columns:
        if df[c].dtype.kind == "f":
            df[c] = df[c].round(3)
    txt = df.to_csv(index=False, lineterminator="\n")
    if not os.path.exists(path) or _read(path) != txt:
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt)
    print(f"  {os.path.basename(path)}: {len(df)} rows")


def era5_hourly(cache, cell):
    v = {k: pd.read_parquet(os.path.join(cache, f"copernicus_era5__{k}.parquet"))[cell] for k in
         ["temperature_2m", "dew_point_2m", "wind_u_component_10m", "wind_v_component_10m", "precipitation"]}
    df = pd.DataFrame({"t": v["temperature_2m"], "td": v["dew_point_2m"], "u": v["wind_u_component_10m"],
                       "v": v["wind_v_component_10m"], "precip": v["precipitation"]}).dropna(subset=["t"])
    df.index = df.index + LOCAL
    return df


def land_hourly(cache, cell):
    t = pd.read_parquet(os.path.join(cache, "copernicus_era5_land__temperature_2m.parquet"))[cell]
    td = pd.read_parquet(os.path.join(cache, "copernicus_era5_land__dew_point_2m.parquet"))[cell]
    df = pd.DataFrame({"t": t, "td": td}).dropna()
    df.index = df.index + LOCAL
    return df


def daily_tx_tn(h):
    g = h["t"].groupby(h.index.floor("D"))
    d = pd.DataFrame({"tmax": g.max(), "tmin": g.min(), "n": g.size()})
    return d[d.n == 24].drop(columns="n")


def year_stats(d, y0=1979, y1=None):
    """Per complete year: mean tmin, nights with tmin >= 30 and >= 28."""
    d = d.copy()
    d["year"] = d.index.year
    g = d.groupby("year")
    out = pd.DataFrame({"days": g.size(), "tmin_mean": g["tmin"].mean(), "tmax_mean": g["tmax"].mean(),
                        "nights30": g["tmin"].apply(lambda s: (s >= 30).sum()),
                        "nights28": g["tmin"].apply(lambda s: (s >= 28).sum())})
    out = out[(out.days >= 360) & (out.index >= y0)]
    return out if y1 is None else out[out.index <= y1]


def grid_check(cache, out):
    """ERA5 cells against ERA5-Land cells and against each other, 1979 to the last complete year."""
    era = {p["point"]: daily_tx_tn(era5_hourly(cache, p["cell"])) for p in POINTS}
    land = {p["point"]: daily_tx_tn(land_hourly(cache, p["cell"])) for p in LAND_POINTS}
    last = min(d.index.max() for d in list(era.values()) + list(land.values())).year - 1
    rows = []
    for name, d in list(era.items()) + list(land.items()):
        ys = year_stats(d, 1979, last)
        src = "ERA5" if name in era else "ERA5-Land"
        cell = next(p["cell"] for p in POINTS + LAND_POINTS if p["point"] == name)
        r_tmin = trend(ys.index.values, ys.tmin_mean.values)
        r_n30 = trend(ys.index.values, ys.nights30.values)
        rows.append({"point": name, "source": src, "cell": cell, "from_year": 1979, "to_year": last,
                     "tmax_mean_c": ys.tmax_mean.mean(), "tmin_mean_c": ys.tmin_mean.mean(),
                     "nights_tmin_ge28_per_year": ys.nights28.mean(), "nights_tmin_ge30_per_year": ys.nights30.mean(),
                     "nights_ge30_1979_1988": ys.loc[1979:1988, "nights30"].mean(),
                     "nights_ge30_last10": ys.loc[last - 9:last, "nights30"].mean(),
                     "tmin_trend_per_decade": r_tmin["slope_per_decade"], "tmin_trend_ci95_low": r_tmin["ci95_low"],
                     "tmin_trend_ci95_high": r_tmin["ci95_high"],
                     "nights30_trend_per_decade": r_n30["slope_per_decade"],
                     "nights30_trend_ci95_low": r_n30["ci95_low"], "nights30_trend_ci95_high": r_n30["ci95_high"]})
    write(pd.DataFrame(rows), os.path.join(out, "grid_cells_compared.csv"))


def read_ghcn(folder):
    g = pd.read_csv(os.path.join(folder, "ghcnd_AEM00041194.csv"), dtype=str)
    g["date"] = pd.to_datetime(g["DATE"])
    for c in ["TMAX", "TMIN"]:
        q = g[c + "_ATTRIBUTES"].fillna(",,").str.split(",").str[1]      # quality flag: blank = passed
        v = pd.to_numeric(g[c], errors="coerce") / 10
        g[c.lower()] = v.where(q.str.strip() == "")
    return g.set_index("date")[["tmax", "tmin"]]


def read_isd(folder):
    frames = []
    for f in sorted(os.listdir(folder)):
        if not f.startswith("isd_"):
            continue
        d = pd.read_csv(os.path.join(folder, f), usecols=["DATE", "REPORT_TYPE", "WND", "TMP", "DEW"], dtype=str)
        frames.append(d)
    d = pd.concat(frames)
    d["time"] = pd.to_datetime(d["DATE"])
    d = d[d.time.dt.minute == 0]
    d["rt"] = d["REPORT_TYPE"].str.strip()
    d = d.sort_values(["time", "rt"]).drop_duplicates("time", keep="first")   # FM-12 sorts before FM-15

    def parse(col, scale, bad):
        p = d[col].str.split(",")
        v = pd.to_numeric(p.str[0], errors="coerce")
        q = p.str[1]
        return (v / scale).where((v != bad) & q.isin(["0", "1", "4", "5", "9", "A", "C", "I", "M", "P", "R", "U"]))

    w = d["WND"].str.split(",")
    ws = pd.to_numeric(w.str[3], errors="coerce")
    ws = (ws / 10).where((ws != 9999) & w.str[4].isin(["0", "1", "4", "5", "9"]))
    out = pd.DataFrame({"t": parse("TMP", 10, 9999).values, "td": parse("DEW", 10, 9999).values, "ws": ws.values},
                       index=pd.DatetimeIndex(d.time.values) + LOCAL)
    return out.dropna()


def isd_daily(obs):
    """Station daily max and min from the hourly reports (local day, at least 20 of 24 hours present)."""
    g = obs["t"].groupby(obs.index.floor("D"))
    d = pd.DataFrame({"tmax": g.max(), "tmin": g.min(), "n": g.size()})
    return d[d.n >= 20].drop(columns="n")


def station_check(cache, folder, out):
    obs_all = read_isd(folder)
    sources = {"GHCN-Daily max/min": read_ghcn(folder).dropna(), "Global Hourly, hourly max/min": isd_daily(obs_all)}
    models = {"ERA5 coast 25.25N 55.25E": daily_tx_tn(era5_hourly(cache, next(p["cell"] for p in POINTS if p["point"] == STATION_CELL_ERA5))),
              "ERA5-Land 25.30N 55.40E": daily_tx_tn(land_hourly(cache, STATION_CELL_LAND))}
    for p in POINTS:
        if p["point"] != STATION_CELL_ERA5:
            models[f"ERA5 {p['point']} {p['cell'].replace('_', ' ')}"] = daily_tx_tn(era5_hourly(cache, p["cell"]))
    rows_m, rows_y = [], []
    for sname, st in sources.items():
        for name, m in models.items():
            j = st.join(m, how="inner", rsuffix="_model")
            j["dtx"] = j["tmax_model"] - j["tmax"]
            j["dtn"] = j["tmin_model"] - j["tmin"]
            for mo, g in j.groupby(j.index.month):
                rows_m.append({"station_source": sname, "model": name, "month": mo, "days": len(g),
                               "tmax_bias_c": g.dtx.mean(), "tmin_bias_c": g.dtn.mean(),
                               "tmax_mae_c": g.dtx.abs().mean(), "tmin_mae_c": g.dtn.abs().mean(),
                               "tmax_corr": g.tmax.corr(g.tmax_model), "tmin_corr": g.tmin.corr(g.tmin_model)})
            if not sname.startswith("Global Hourly"):
                continue
            # Years with 330+ matched days; counts are taken on the matched days only and scaled to 365 days.
            j["year"] = j.index.year
            cnt = j.groupby("year").size()
            good = cnt[cnt >= 330].index
            jj = j[j.year.isin(good)]
            gy = jj.groupby("year")
            scale = 365 / gy.size()
            s_tn, m_tn = gy["tmin"].mean(), gy["tmin_model"].mean()
            s_n30 = gy["tmin"].apply(lambda s: (s >= 30).sum()) * scale
            m_n30 = gy["tmin_model"].apply(lambda s: (s >= 30).sum()) * scale
            rs, rm = trend(s_tn.index.values, s_tn.values), trend(m_tn.index.values, m_tn.values)
            rs30, rm30 = trend(s_n30.index.values, s_n30.values), trend(m_n30.index.values, m_n30.values)
            rows_y.append({"model": name, "years_used": len(good), "first_year": int(good.min()),
                           "last_year": int(good.max()), "tmax_bias_c": jj.dtx.mean(), "tmin_bias_c": jj.dtn.mean(),
                           "nights_ge30_per_year_station": s_n30.mean(), "nights_ge30_per_year_model": m_n30.mean(),
                           "tmin_trend_station_per_decade": rs["slope_per_decade"],
                           "tmin_trend_station_ci95": f"{rs['ci95_low']:.2f} to {rs['ci95_high']:.2f}",
                           "tmin_trend_model_per_decade": rm["slope_per_decade"],
                           "tmin_trend_model_ci95": f"{rm['ci95_low']:.2f} to {rm['ci95_high']:.2f}",
                           "nights30_trend_station_per_decade": rs30["slope_per_decade"],
                           "nights30_trend_station_ci95": f"{rs30['ci95_low']:.1f} to {rs30['ci95_high']:.1f}",
                           "nights30_trend_model_per_decade": rm30["slope_per_decade"],
                           "nights30_trend_model_ci95": f"{rm30['ci95_low']:.1f} to {rm30['ci95_high']:.1f}"})
    write(pd.DataFrame(rows_m), os.path.join(out, "station_bias_daily_by_month.csv"))
    write(pd.DataFrame(rows_y), os.path.join(out, "station_bias_summary.csv"))

    # Evening hours: station T, Td, wind -> UTCI, against ERA5 coast cell at the same hours
    obs = obs_all.copy()
    obs = obs[obs.index.hour.isin(EVENING_HOURS)]
    obs["rh"] = relative_humidity(obs.t.values, obs.td.values)
    obs["utci"] = utci_shade(obs.t.values, obs.rh.values, obs.ws.values)
    rows = []
    for name, cell in [("ERA5 coast 25.25N 55.25E", next(p["cell"] for p in POINTS if p["point"] == "coast")),
                       ("ERA5 inland 25.00N 55.50E", next(p["cell"] for p in POINTS if p["point"] == "inland"))]:
        m = derive_hourly(era5_hourly(cache, cell))
        j = obs.join(m[["t", "td", "ws", "utci"]], how="inner", rsuffix="_m")
        for mo, g in j.groupby(j.index.month):
            ps = ((g.utci > UTCI_PLEASANT_LOW) & (g.utci <= UTCI_PLEASANT_HIGH)).mean()
            pm = ((g.utci_m > UTCI_PLEASANT_LOW) & (g.utci_m <= UTCI_PLEASANT_HIGH)).mean()
            rows.append({"model": name, "month": mo, "evening_hours_matched": len(g),
                         "first_year": int(g.index.year.min()), "last_year": int(g.index.year.max()),
                         "t_bias_c": (g.t_m - g.t).mean(), "dewpoint_bias_c": (g.td_m - g.td).mean(),
                         "wind_bias_ms": (g.ws_m - g.ws).mean(), "utci_bias_c": (g.utci_m - g.utci).mean(),
                         "pleasant_share_station": ps, "pleasant_share_model": pm})
    write(pd.DataFrame(rows), os.path.join(out, "station_bias_evening_by_month.csv"))

    # Pleasant evening hours per year, station against ERA5, on the matched hours of years with 90 %+ of evening hours
    rows = []
    for name, cell in [("ERA5 coast 25.25N 55.25E", next(p["cell"] for p in POINTS if p["point"] == "coast")),
                       ("ERA5 inland 25.00N 55.50E", next(p["cell"] for p in POINTS if p["point"] == "inland"))]:
        m = derive_hourly(era5_hourly(cache, cell))
        j = obs.join(m[["utci"]], how="inner", rsuffix="_m")
        j["year"] = j.index.year
        j["ps"] = (j.utci > UTCI_PLEASANT_LOW) & (j.utci <= UTCI_PLEASANT_HIGH)
        j["pm"] = (j.utci_m > UTCI_PLEASANT_LOW) & (j.utci_m <= UTCI_PLEASANT_HIGH)
        g = j.groupby("year")
        n = g.size()
        full = 6 * pd.Series([366 if pd.Timestamp(f"{y}-12-31").dayofyear == 366 else 365 for y in n.index], index=n.index)
        good = n[n >= 0.9 * full].index
        ps = (g["ps"].sum() / n * full)[good]
        pm = (g["pm"].sum() / n * full)[good]
        rs, rm = trend(ps.index.values, ps.values), trend(pm.index.values, pm.values)
        rows.append({"model": name, "years_used": len(good), "first_year": int(min(good)), "last_year": int(max(good)),
                     "pleasant_evening_hours_per_year_station": ps.mean(),
                     "pleasant_evening_hours_per_year_model": pm.mean(),
                     "trend_station_per_decade": rs["slope_per_decade"],
                     "trend_station_ci95": f"{rs['ci95_low']:.0f} to {rs['ci95_high']:.0f}",
                     "trend_model_per_decade": rm["slope_per_decade"],
                     "trend_model_ci95": f"{rm['ci95_low']:.0f} to {rm['ci95_high']:.0f}"})
    write(pd.DataFrame(rows), os.path.join(out, "station_bias_evening_summary.csv"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="cache")
    ap.add_argument("--station", default="station")
    ap.add_argument("--out", default="checks")
    ap.add_argument("--download", action="store_true")
    a = ap.parse_args()
    if a.download:
        download(a.station)
        return
    os.makedirs(a.out, exist_ok=True)
    grid_check(a.cache, a.out)
    station_check(a.cache, a.station, a.out)


if __name__ == "__main__":
    main()
