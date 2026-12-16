"""The grid cells read over Dubai, and the named points the tables report.

ERA5 is on a 0.25 degree grid (about 28 km by 25 km here); ERA5-Land on a 0.1 degree grid (about 11 km by 10 km).
A value belongs to the grid point; the land fraction is ERA5's land-sea mask at that point (0 = sea, 1 = land).
"""

def _block(lat0, lat1, lon0, lon1, res):
    n = round((lat1 - lat0) / res) + 1
    m = round((lon1 - lon0) / res) + 1
    i0 = round((lat0 + 90) / res)
    j0 = round((lon0 + 180) / res)
    return {"i0": i0, "i1": i0 + n, "j0": j0, "j1": j0 + m,
            "lats": [round(lat0 + k * res, 2) for k in range(n)],
            "lons": [round(lon0 + k * res, 2) for k in range(m)]}


# ERA5: 25.00-25.25 N, 55.00-55.50 E (six cells)
ERA5_BLOCK = _block(25.0, 25.25, 55.0, 55.5, 0.25)
# ERA5-Land: 25.0-25.3 N, 55.1-55.5 E (twenty cells; sea cells are empty in ERA5-Land)
LAND_BLOCK = _block(25.0, 25.3, 55.1, 55.5, 0.1)

# Sea cell off Jumeirah and the Palm, for sea surface temperature (ERA5 land fraction 0.00).
# ARCO-ERA5 indexes latitude from 90 N down and longitude from 0 E.
SST_CELL = {"name": "25.25N_55.00E", "lat": 25.25, "lon": 55.0,
            "arco_i": round((90 - 25.25) / 0.25), "arco_j": round(55.0 / 0.25)}

# Named points used in the tables. land_fraction: ERA5 land-sea mask, read from ARCO-ERA5.
POINTS = [
    {"point": "coast", "source": "ERA5", "cell": "25.25N_55.25E", "lat": 25.25, "lon": 55.25, "land_fraction": 0.42,
     "covers": "Downtown, Business Bay, Jumeirah, Deira and the airport; the cell is part sea"},
    {"point": "coast_west", "source": "ERA5", "cell": "25.00N_55.00E", "lat": 25.0, "lon": 55.0, "land_fraction": 0.48,
     "covers": "Dubai Marina, JLT, Palm Jumeirah and Jebel Ali; the cell is part sea"},
    {"point": "suburbs", "source": "ERA5", "cell": "25.00N_55.25E", "lat": 25.0, "lon": 55.25, "land_fraction": 0.86,
     "covers": "Al Barsha South, Dubai Hills, JVC, Motor City, Arabian Ranches"},
    {"point": "inland", "source": "ERA5", "cell": "25.00N_55.50E", "lat": 25.0, "lon": 55.5, "land_fraction": 1.00,
     "covers": "Academic City, Al Warqa east, desert edge; all land"},
]
# ERA5-Land check points (temperature and dew point only)
LAND_POINTS = [
    {"point": "land_downtown", "cell": "25.20N_55.30E", "covers": "Downtown and Business Bay"},
    {"point": "land_marina", "cell": "25.10N_55.20E", "covers": "Al Sufouh, Barsha, Marina side inland edge"},
    {"point": "land_airport", "cell": "25.30N_55.40E", "covers": "Dubai International airport, Al Qusais"},
    {"point": "land_inland", "cell": "25.00N_55.50E", "covers": "Academic City, desert edge"},
]
