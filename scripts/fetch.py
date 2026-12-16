"""Download hourly ERA5 and ERA5-Land values for a small block of grid cells over Dubai.

Reads Open-Meteo's copy of ERA5 on AWS Open Data (s3://openmeteo, CC BY 4.0, no account needed) and, for sea surface
temperature before 2025, Google's ARCO-ERA5 copy (gs://gcp-public-data-arco-era5). Only a few grid cells are read
from each file, so the whole history is a few hundred megabytes of traffic.

    python scripts/fetch.py --cache cache            # first run: everything since 1940
    python scripts/fetch.py --cache cache --recent   # monthly: re-read the latest chunks only

Output: one Parquet file per source and variable in the cache folder, hourly, UTC, one column per grid cell.
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import os
import re
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from grid import ERA5_BLOCK, LAND_BLOCK, SST_CELL  # noqa: E402

BUCKET = "openmeteo/data"
ERA5_VARS = ["temperature_2m", "dew_point_2m", "wind_u_component_10m", "wind_v_component_10m", "precipitation"]
LAND_VARS = ["temperature_2m", "dew_point_2m"]
CHUNK_HOURS = 504          # one Open-Meteo time chunk = 21 days
EPOCH = pd.Timestamp("1970-01-01")
ARCO = "https://storage.googleapis.com/gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3"
SST_DAYS = (5, 15, 25)   # days of each month sampled for sea temperature (12:00 UTC); ERA5 sea temperature changes slowly


def s3():
    import s3fs
    return s3fs.S3FileSystem(anon=True, config_kwargs={"max_pool_connections": 32})


def list_files(fs, domain, var):
    names = [p.split("/")[-1] for p in fs.ls(f"{BUCKET}/{domain}/{var}")]
    years = sorted(int(re.findall(r"\d+", n)[0]) for n in names if n.startswith("year_"))
    chunks = sorted(int(re.findall(r"\d+", n)[0]) for n in names if n.startswith("chunk_"))
    return years, chunks


def read_block(fs, path, block, tries=5):
    from omfiles import OmFileReader
    i0, i1, j0, j1 = block["i0"], block["i1"], block["j0"], block["j1"]
    for k in range(tries):
        try:
            r = OmFileReader.from_fsspec(fs, path)
            a = np.asarray(r[i0:i1, j0:j1, :], dtype="float32")
            r.close()
            return a
        except Exception as e:  # network hiccups: wait and retry
            if k == tries - 1:
                raise
            time.sleep(3 * (k + 1))


def block_frame(arr, start, block):
    """(lat, lon, time) array -> DataFrame with one column per cell, index = UTC hour."""
    n = arr.shape[2]
    idx = pd.date_range(start, periods=n, freq="h")
    cols = {}
    for a, lat in enumerate(block["lats"]):
        for b, lon in enumerate(block["lons"]):
            cols[f"{lat:.2f}N_{lon:.2f}E"] = arr[a, b, :]
    return pd.DataFrame(cols, index=idx)


def fetch_omfiles(fs, domain, var, block, cache, recent, workers):
    out = os.path.join(cache, f"{domain}__{var}.parquet")
    years, chunks = list_files(fs, domain, var)
    tasks = []
    if not (recent and os.path.exists(out)):
        tasks += [(f"{BUCKET}/{domain}/{var}/year_{y}.om", pd.Timestamp(f"{y}-01-01")) for y in years]
        tasks += [(f"{BUCKET}/{domain}/{var}/chunk_{c}.om", EPOCH + pd.Timedelta(hours=c * CHUNK_HOURS)) for c in chunks]
    else:
        # ERA5T (the first months) is replaced by final ERA5 two to three months later: re-read about 5 months.
        tasks += [(f"{BUCKET}/{domain}/{var}/chunk_{c}.om", EPOCH + pd.Timedelta(hours=c * CHUNK_HOURS)) for c in chunks[-8:]]
    # Year files and the first time chunk overlap by a few days (late December 2021). Frames are joined in task
    # order (years, then chunks) and sorted stably, so the chunk always wins, however the downloads finish.
    with cf.ThreadPoolExecutor(workers) as ex:
        results = list(ex.map(lambda t: read_block(fs, t[0], block), tasks))
    frames = [block_frame(a, s, block) for a, (p, s) in zip(results, tasks)]
    new = pd.concat(frames).sort_index(kind="stable")
    new = new[~new.index.duplicated(keep="last")]
    if recent and os.path.exists(out):
        old = pd.read_parquet(out)
        new = pd.concat([old[old.index < new.index.min()], new])
    new = new.dropna(how="all")
    new.index.name = "time_utc"
    new.to_parquet(out, compression="zstd")
    print(f"{domain} {var}: {len(new):,} hours, {new.index.min()} .. {new.index.max()}", flush=True)


def arco_sst(t_index, tries=5):
    import numcodecs
    import requests
    i, j = SST_CELL["arco_i"], SST_CELL["arco_j"]
    for k in range(tries):
        try:
            r = requests.get(f"{ARCO}/sea_surface_temperature/{t_index}.0.0", timeout=(10, 60))
            if r.status_code == 404:
                return np.nan
            r.raise_for_status()
            a = np.frombuffer(numcodecs.Blosc().decode(r.content), "<f4").reshape(721, 1440)
            return float(a[i, j]) - 273.15
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(3 * (k + 1))


def fetch_sst(cache, end, recent, workers):
    """Sea temperature, three samples a month, saved year by year so an interrupted run resumes."""
    out = os.path.join(cache, "arco__sea_surface_temperature.parquet")
    part = os.path.join(cache, "sst_years")
    os.makedirs(part, exist_ok=True)
    first = 1940
    if recent and os.path.exists(out):
        first = pd.read_parquet(out).index.max().year - 1
    for y in range(first, end.year + 1):
        f = os.path.join(part, f"{y}.parquet")
        if os.path.exists(f) and y < end.year - 1 and not recent:
            continue
        times = [pd.Timestamp(y, m, d, 12) for m in range(1, 13) for d in SST_DAYS if pd.Timestamp(y, m, d) <= end]
        hours = [int((t - pd.Timestamp("1900-01-01")) / pd.Timedelta(hours=1)) for t in times]
        with cf.ThreadPoolExecutor(workers) as ex:
            vals = list(ex.map(arco_sst, hours))
        pd.DataFrame({SST_CELL["name"]: np.array(vals, dtype="float32")},
                     index=pd.DatetimeIndex(times, name="time_utc")).to_parquet(f)
        print(f"  sea temperature {y}: {sum(np.isfinite(vals))} samples", flush=True)
    new = pd.concat([pd.read_parquet(os.path.join(part, f)) for f in sorted(os.listdir(part))]).sort_index().dropna()
    new = new[~new.index.duplicated(keep="last")]
    new.to_parquet(out, compression="zstd")
    print(f"ARCO sea_surface_temperature: {len(new):,} samples, {new.index.min()} .. {new.index.max()}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="cache")
    ap.add_argument("--recent", action="store_true", help="re-read only the latest months")
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--only", default="", help="comma list: era5,land,sst")
    a = ap.parse_args()
    os.makedirs(a.cache, exist_ok=True)
    only = set(a.only.split(",")) if a.only else {"era5", "land", "sst"}
    fs = s3()
    if "era5" in only:
        for v in ERA5_VARS:
            fetch_omfiles(fs, "copernicus_era5", v, ERA5_BLOCK, a.cache, a.recent, a.workers)
    if "land" in only:
        for v in LAND_VARS:
            fetch_omfiles(fs, "copernicus_era5_land", v, LAND_BLOCK, a.cache, a.recent, a.workers)
    if "sst" in only:
        fetch_sst(a.cache, pd.Timestamp(dt.date.today()), a.recent, a.workers)


if __name__ == "__main__":
    main()
