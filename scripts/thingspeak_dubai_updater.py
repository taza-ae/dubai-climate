#!/usr/bin/env python3
"""
ThingSpeak Open Data Updater for Dubai Coastal Climate & Air Quality.

Reads Taza's open CC BY 4.0 Dubai climate (monthly.csv) and air quality
(monitor_monthly.csv) tables from local files or public raw GitHub URLs and
pushes the latest coastal reading to a public ThingSpeak research channel.

Channel field mapping (matching ThingSpeak channel configuration):
  field1 = Temp_C (monthly mean temperature, deg C)
  field2 = DewPoint_C (monthly mean dew point, deg C)
  field3 = Humidity_Pct (monthly mean relative humidity, %)
  field4 = PM25_ugm3 (monthly mean PM2.5, ug/m^3)
  field5 = HotNights_Tmin_GE28 (days with min temp >= 28 C)
  field6 = SeaTemp_C (monthly mean sea surface temperature, deg C)

Zero external dependencies (Python 3 standard library only).
Author: Taza <info@taza.ae> — https://taza.ae/open-data/ — MIT License.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Dict, Optional

DEFAULT_CLIMATE_URL = "https://raw.githubusercontent.com/taza-ae/dubai-climate/main/data/monthly.csv"
DEFAULT_AIR_URL = "https://raw.githubusercontent.com/taza-ae/dubai-air/main/data/monitor_monthly.csv"
THINGSPEAK_UPDATE_URL = "https://api.thingspeak.com/update.json"


def _read_text(source: str, timeout: int = 20, retries: int = 4) -> str:
    if source.startswith(("http://", "https://")):
        last_err: Optional[Exception] = None
        for attempt in range(retries):
            req = urllib.request.Request(
                source,
                headers={"User-Agent": "taza-thingspeak-updater/1.0 (+https://taza.ae/open-data/)"},
            )
            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    return resp.read().decode("utf-8")
            except urllib.error.HTTPError as exc:
                last_err = exc
                if exc.code >= 500 and attempt + 1 < retries:
                    time.sleep(2 ** attempt)
                    continue
                raise
            except urllib.error.URLError as exc:
                last_err = exc
                if attempt + 1 < retries:
                    time.sleep(2 ** attempt)
                    continue
                raise
        if last_err is not None:
            raise last_err
    with open(source, "r", encoding="utf-8") as fh:
        return fh.read()


def load_latest_climate(source: str, point: str = "coast") -> Dict[str, str]:
    """Return the most recent complete monthly climate row for the requested point."""
    rows = list(csv.DictReader(io.StringIO(_read_text(source))))
    filtered = [
        r for r in rows
        if r.get("point", "").strip() == point and r.get("tmean_c", "").strip() != ""
    ]
    complete = [r for r in filtered if r.get("complete", "1").strip() == "1"]
    candidates = complete or filtered
    if not candidates:
        raise ValueError(f"No climate rows found for point={point!r} in {source}")
    candidates.sort(key=lambda r: (int(r["year"]), int(r["month"])))
    return candidates[-1]


def load_latest_air(source: str) -> Dict[str, str]:
    """Return the most recent monthly PM2.5 monitor row."""
    rows = list(csv.DictReader(io.StringIO(_read_text(source))))
    valid = [r for r in rows if r.get("pm25_mean", "").strip() != ""]
    if not valid:
        raise ValueError(f"No air-quality rows found in {source}")
    valid.sort(key=lambda r: (int(r["year"]), int(r["month"])))
    return valid[-1]


def build_thingspeak_payload(
    climate_row: Dict[str, str],
    air_row: Dict[str, str],
) -> Dict[str, str]:
    """Construct the ThingSpeak update field dictionary (excluding API key)."""
    c_ym = f"{int(climate_row['year']):04d}-{int(climate_row['month']):02d}"
    a_ym = f"{int(air_row['year']):04d}-{int(air_row['month']):02d}"
    payload = {
        "field1": str(round(float(climate_row["tmean_c"]), 2)),
        "field2": str(round(float(climate_row["dewpoint_mean_c"]), 2)),
        "field3": str(round(float(climate_row["rh_mean_pct"]), 2)),
        "field4": str(round(float(air_row["pm25_mean"]), 2)),
        "field5": str(int(float(climate_row.get("days_tmin_ge28", 0) or 0))),
        "status": (
            f"Dubai coast climate {c_ym} & PM2.5 {a_ym} | "
            f"Taza Open Data https://taza.ae/open-data/"
        ),
    }
    sea = climate_row.get("sea_temp_c", "").strip()
    if sea:
        payload["field6"] = str(round(float(sea), 2))
    return payload


def push_to_thingspeak(payload: Dict[str, str], api_key: str, timeout: int = 20) -> Dict[str, object]:
    """POST field values to ThingSpeak Write API."""
    body_params = dict(payload)
    body_params["api_key"] = api_key
    encoded = urllib.parse.urlencode(body_params).encode("utf-8")
    req = urllib.request.Request(
        THINGSPEAK_UPDATE_URL,
        data=encoded,
        method="POST",
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": "taza-thingspeak-updater/1.0 (+https://taza.ae/open-data/)",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Update a ThingSpeak channel with Dubai coastal climate & PM2.5 open data."
    )
    parser.add_argument("--climate-csv", default=DEFAULT_CLIMATE_URL, help="Local path or URL to monthly.csv")
    parser.add_argument("--air-csv", default=DEFAULT_AIR_URL, help="Local path or URL to monitor_monthly.csv")
    parser.add_argument("--point", default="coast", help="Climate station point (default: coast)")
    parser.add_argument(
        "--api-key",
        default=os.environ.get("THINGSPEAK_WRITE_API_KEY", ""),
        help="ThingSpeak Channel Write API Key (or set THINGSPEAK_WRITE_API_KEY)",
    )
    parser.add_argument("--dry-run", action="store_true", help="Print payload JSON without posting to ThingSpeak")
    args = parser.parse_args(argv)

    climate_row = load_latest_climate(args.climate_csv, point=args.point)
    air_row = load_latest_air(args.air_csv)
    payload = build_thingspeak_payload(climate_row, air_row)

    if args.dry_run:
        print(json.dumps({"dry_run": True, "endpoint": THINGSPEAK_UPDATE_URL, "payload": payload}, indent=2))
        return 0

    if not args.api_key:
        print("Error: provide --api-key or set THINGSPEAK_WRITE_API_KEY (or pass --dry-run).", file=sys.stderr)
        return 2

    result = push_to_thingspeak(payload, args.api_key)
    print(json.dumps({"ok": True, "entry_id": result.get("entry_id"), "created_at": result.get("created_at")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
