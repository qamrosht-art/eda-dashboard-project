"""Read the original UCI file and keep one observation per local hour."""
from pathlib import Path
import numpy as np
import pandas as pd

SOURCE = Path(__file__).parent / "data" / "SeoulBikeData.csv"
FIELDS = ["Date", "Rentals", "Hour", "Temp", "Humidity", "Wind", "Visibility",
          "Dew", "Sun", "Rain", "Snow", "Season", "Holiday", "Service"]
WEEK = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
SEASONS = ["Winter", "Spring", "Summer", "Autumn"]


def read_raw(path=SOURCE):
    return pd.read_csv(path, encoding="latin1")


def clean(raw):
    """Normalize headers by name, retaining any additional columns."""
    original = ["Date", "Rented Bike Count", "Hour", "Temperature(°C)", "Humidity(%)",
                "Wind speed (m/s)", "Visibility (10m)", "Dew point temperature(°C)",
                "Solar Radiation (MJ/m2)", "Rainfall(mm)", "Snowfall (cm)",
                "Seasons", "Holiday", "Functioning Day"]
    d = raw.rename(columns=dict(zip(original, FIELDS))).copy()
    d["Date"] = pd.to_datetime(d.Date, format="%d/%m/%Y", errors="coerce")
    for col in FIELDS[1:11]:
        d[col] = pd.to_numeric(d[col], errors="coerce")
    for col in FIELDS[11:]:
        d[col] = d[col].str.strip().replace("", pd.NA)
    d = d.dropna(subset=FIELDS).drop_duplicates()
    d = d[d.Hour.isin(range(24)) & d.Rentals.ge(0)].copy()
    d["Time"] = d.Date + pd.to_timedelta(d.Hour, unit="h")
    if d.Time.duplicated().any():
        raise ValueError("Conflicting observations for the same hour")
    d["Day"] = d.Date.dt.day_of_week.map(dict(enumerate(WEEK)))
    d["Weather"] = np.select([d.Rain.gt(0), d.Snow.gt(0)], ["Rain", "Snow"], "Dry")
    d["Period"] = pd.cut(d.Hour, [-1, 5, 11, 17, 23],
                         labels=["Night", "Morning", "Afternoon", "Evening"])
    d["Status"] = d.Service.map({"Yes": "Open", "No": "Closed"})
    d["Calendar"] = d.Holiday.replace({"No Holiday": "Regular"})
    return d.sort_values("Time").reset_index(drop=True)


def select(d, dates, season, temps, days, query, status):
    keep = d.Date.between(pd.Timestamp(dates[0]), pd.Timestamp(dates[-1]))
    keep &= d.Temp.between(*temps)
    if season != "All seasons":
        keep &= d.Season.eq(season)
    if days:
        keep &= d.Day.isin(days)
    if status != "All hours":
        keep &= d.Status.eq(status)
    if query.strip():
        cols = ["Weather", "Day", "Period", "Calendar", "Season", "Status"]
        labels = d[cols].astype(str).agg(" ".join, axis=1)
        keep &= labels.str.contains(query.strip(), case=False, regex=False)
    return d.loc[keep]
