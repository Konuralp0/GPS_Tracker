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

    # --- GPS Signal Stability -------------------------------------------
    # Jitter = deviation from rolling 10-second median movement
    df["movement_m"] = df["distance_m"].fillna(0)

    # 10-sec rolling median
    roll = df["movement_m"].rolling(window=10, min_periods=1).median()

    df["gps_jitter"] = abs(df["movement_m"] - roll)

    # Normalize to [0,1] using max jitter
    max_j = df["gps_jitter"].max()
    if max_j > 0:
        df["gps_signal"] = 1 - (df["gps_jitter"] / max_j)
    else:
        df["gps_signal"] = 1.0  # perfect signal


    return df.drop(columns=["prev_lat", "prev_lon", "prev_time"])

def remove_outliers(df: pd.DataFrame) -> pd.DataFrame:
    """
    Removes only *true* GPS errors:
      - jumps > 200 meters between points (urban GPS spikes)
      - speeds > 150 km/h (impossible in this dataset)
    Everything else is preserved.
    """

    df = compute_features(df)

    # Urban GPS rarely jumps > 200 meters in 1 sec
    max_jump_m = 200

    # City driving rarely exceeds 120 km/h
    max_speed_m_s = 150 / 3.6

    mask = (
        (df["distance_m"] <= max_jump_m) &
        (df["speed_m_s"] <= max_speed_m_s)
    )

    cleaned = df[mask].copy()

    # Recompute distances & speeds after dropping
    cleaned = compute_features(cleaned)

    return cleaned.reset_index(drop=True)

