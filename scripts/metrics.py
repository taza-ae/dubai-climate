"""Formulas used by build.py. Each one names its published source.

Pleasant evening: the Universal Thermal Climate Index (UTCI), Bröde et al. 2012, Int J Biometeorol 56:481-494,
doi:10.1007/s00484-011-0454-1; assessment scale in Jendritzky, de Dear and Havenith 2012, Int J Biometeorol
56:421-428, doi:10.1007/s00484-011-0513-7. "No thermal stress" is UTCI above 9 °C and up to 26 °C; 26-32 °C is
"moderate heat stress", 32-38 °C "strong heat stress". Computed with pythermalcomfort's implementation of the
operational polynomial, with mean radiant temperature set equal to air temperature: a shaded balcony or an evening
after sunset. That assumption is stated wherever the number is used.
"""
import numpy as np
import pandas as pd
from scipy import stats

EVENING_HOURS = [18, 19, 20, 21, 22, 23]      # local clock hours, 18:00 to 23:59
UTCI_PLEASANT_LOW = 9.0                         # above this: no cold stress
UTCI_PLEASANT_HIGH = 26.0                       # up to this: no heat stress
UTCI_THRESHOLDS = [24, 26, 28, 30, 32]          # upper limits for the sensitivity table


def relative_humidity(t, td):
    """Magnus form, Alduchov and Eskridge 1996 (J Appl Meteorol 35:601-609), over water."""
    a, b = 17.625, 243.04
    return np.clip(100 * np.exp(a * td / (b + td) - a * t / (b + t)), 0, 100)


def wet_bulb_stull(t, rh):
    """Stull 2011, J Appl Meteorol Climatol 50:2267-2269, doi:10.1175/JAMC-D-11-0143.1.
    Valid for RH 5-99 % and T -20 to 50 °C at sea-level pressure; error within about 1 °C."""
    return (t * np.arctan(0.151977 * np.sqrt(rh + 8.313659)) + np.arctan(t + rh) - np.arctan(rh - 1.676331)
            + 0.00391838 * rh ** 1.5 * np.arctan(0.023101 * rh) - 4.686035)


def utci_shade(t, rh, wind10):
    from pythermalcomfort.models import utci
    v = np.clip(wind10, 0.5, 17.0)   # the polynomial's valid wind range at 10 m
    r = utci(tdb=np.asarray(t, float), tr=np.asarray(t, float), v=np.asarray(v, float), rh=np.asarray(rh, float),
             limit_inputs=False, round_output=False)
    return np.round(np.asarray(r.utci, float), 2)


def derive_hourly(df):
    out = df.copy()
    out["rh"] = relative_humidity(out["t"].values, out["td"].values)
    out["ws"] = np.hypot(out["u"].values, out["v"].values)
    out["tw"] = wet_bulb_stull(out["t"].values, out["rh"].values)
    out["utci"] = utci_shade(out["t"].values, out["rh"].values, out["ws"].values)
    return out


def trend(years, values):
    """Least-squares trend per decade with a 95 % interval widened for lag-1 autocorrelation of the residuals
    (effective sample size, Santer et al. 2000, J Geophys Res 105:7337-7356)."""
    x = np.asarray(years, float)
    y = np.asarray(values, float)
    n = len(x)
    if n < 10:
        return {"slope_per_decade": np.nan, "ci95_low": np.nan, "ci95_high": np.nan, "n_years": n,
                "r1": np.nan, "n_effective": np.nan, "p_value": np.nan}
    b, a = np.polyfit(x, y, 1)
    res = y - (a + b * x)
    r1 = np.corrcoef(res[:-1], res[1:])[0, 1] if np.std(res) > 0 else 0.0
    r1 = max(r1, 0.0)
    ne = n * (1 - r1) / (1 + r1)
    s2 = np.sum(res ** 2) / (ne - 2) if ne > 2 else np.nan
    se = np.sqrt(s2 / np.sum((x - x.mean()) ** 2))
    df = max(ne - 2, 1)
    tcrit = stats.t.ppf(0.975, df)
    p = 2 * stats.t.sf(abs(b / se), df) if se > 0 else 0.0
    return {"slope_per_decade": 10 * b, "ci95_low": 10 * (b - tcrit * se), "ci95_high": 10 * (b + tcrit * se),
            "n_years": n, "r1": round(r1, 3), "n_effective": round(ne, 1), "p_value": round(float(p), 4)}
