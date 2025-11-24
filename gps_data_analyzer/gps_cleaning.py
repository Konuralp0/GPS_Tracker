# gps_cleaning.py

import pandas as pd
import numpy as np
from math import radians, sin, cos, asin, sqrt


def haversine_distance_m(lat1, lon1, lat2, lon2):
    rlat1, rlon1, rlat2, rlon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = rlat2 - rlat1
    dlon = rlon2 - rlon1
    a = sin(dlat / 2) ** 2 + cos(rlat1) * cos(rlat2) * sin(dlon / 2) ** 2
    c = 2 * asin(np.sqrt(a))
    return 6371000 * c


def compute_features(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df

    df = df.sort_values("timestamp").copy()

    df["prev_lat"] = df["lat"].shift(1)
    df["prev_lon"] = df["lon"].shift(1)
    df["prev_time"] = df["timestamp"].shift(1)

    def _dist(row):
        if pd.isna(row["prev_lat"]):
            return 0.0
        return haversine_distance_m(
            float(row["prev_lat"]),
            float(row["prev_lon"]),
            float(row["lat"]),
            float(row["lon"]),
        )

    df["distance_m"] = df.apply(_dist, axis=1)
    df["delta_t_s"] = (df["timestamp"] - df["prev_time"]).dt.total_seconds()
    df["delta_t_s"] = df["delta_t_s"].fillna(0)

    df["speed_m_s_calc"] = df["distance_m"] / df["delta_t_s"].replace(0, np.nan)
    df["speed_m_s_calc"] = df["speed_m_s_calc"].fillna(0)

    if "speed_kmh" in df.columns:
        df["speed_m_s_gps"] = df["speed_kmh"] / 3.6
        df["speed_m_s"] = (df["speed_m_s_calc"] + df["speed_m_s_gps"]) / 2
    else:
        df["speed_m_s"] = df["speed_m_s_calc"]

    df["cumulative_distance_m"] = df["distance_m"].cumsum()

    return df.drop(columns=["prev_lat", "prev_lon", "prev_time"])


def remove_outliers(df: pd.DataFrame) -> pd.DataFrame:
    # no dropping, just computing
    df = compute_features(df)
    return df.reset_index(drop=True)
