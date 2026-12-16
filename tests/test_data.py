"""Checks run by GitHub Actions on every push and after every monthly update."""
import json
import os
import re

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
POINTS = {"coast", "coast_west", "suburbs", "inland"}


def read(name):
    return pd.read_csv(os.path.join(DATA, name))


def documented_columns():
    text = open(os.path.join(ROOT, "DATA.md"), encoding="utf-8").read()
    return set(re.findall(r"^\| `([a-z0-9_]+)` \|", text, flags=re.M))


def test_every_column_is_described():
    doc = documented_columns()
    for f in ["monthly.csv", "yearly.csv", "daily.csv.gz", "comfort_by_decade_month_hour.csv", "normals.csv",
              "decades.csv", "trends.csv", "balcony_threshold_sensitivity.csv"]:
        cols = set(pd.read_csv(os.path.join(DATA, f), nrows=1).columns)
        missing = cols - doc
        assert not missing, f"{f}: columns not in DATA.md: {sorted(missing)}"


def test_monthly_shape_and_ranges():
    m = read("monthly.csv")
    assert set(m.point) == POINTS
    assert m.groupby("point").size().nunique() == 1
    assert m.year.min() == 1940
    assert m.tmean_c.between(10, 42).all()
    assert (m.tmin_c <= m.tmean_c).all() and (m.tmean_c <= m.tmax_c).all()
    assert m.evening_pleasant_share.between(0, 1).all()
    assert (m.evening_pleasant_hours <= m.evening_utci_le26_hours).all()
    for a, b in [(24, 26), (26, 28), (28, 30), (30, 32)]:
        assert (m[f"evening_utci_le{a}_hours"] <= m[f"evening_utci_le{b}_hours"]).all()
    assert (m.days_tmin_ge30 <= m.days_tmin_ge28).all() and (m.days_tmin_ge28 <= m.days_tmin_ge25).all()
    assert (m.cdd24 <= m.cdd18).all() and (m.cdd18 >= 0).all()
    c = m[m.complete == 1]
    assert (c.evening_hours == 6 * c.days).all()
    assert m.sea_temp_c.dropna().between(15, 37).all()


def test_daily_adds_up_to_monthly():
    d = pd.read_csv(os.path.join(DATA, "daily.csv.gz"))
    m = read("monthly.csv")
    d["year"] = d.date.str[:4].astype(int)
    d["month"] = d.date.str[5:7].astype(int)
    s = d.groupby(["point", "year", "month"]).agg(cdd18=("cdd18", "sum"), n=("date", "size")).reset_index()
    j = s.merge(m, on=["point", "year", "month"], suffixes=("", "_m"))
    assert len(j) == len(m)
    assert (j.n == j.days).all()
    assert (abs(j.cdd18 - j.cdd18_m) < 0.5).all()


def test_yearly_complete_years():
    y = read("yearly.csv")
    meta = json.load(open(os.path.join(DATA, "meta.json")))
    assert y.year.max() == meta["last_complete_year"]
    full = y[(y.year > 1940)]
    assert (full.complete == 1).all()
    assert full.days.between(365, 366).all()


def test_comfort_table_and_demo_agree():
    c = read("comfort_by_decade_month_hour.csv")
    assert c.share_pleasant.between(0, 1).all()
    assert c.groupby("point").size().nunique() == 1
    demo = json.load(open(os.path.join(ROOT, "docs", "comfort.json")))
    r = c[(c.point == "coast") & (c.decade == 1980) & (c.month == 10) & (c.hour == 20)].iloc[0]
    k = demo["decades"].index(1980)
    assert demo["data"]["coast"]["pleasant"][k][9 * 24 + 20] == round(100 * r.share_pleasant)


def test_trends_have_intervals():
    t = read("trends.csv")
    assert (t.ci95_low <= t.slope_per_decade).all() and (t.slope_per_decade <= t.ci95_high).all()
    assert set(t.from_year) == {1950, 1979, 1991}
