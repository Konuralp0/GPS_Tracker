import pandas as pd
import numpy as np
from math import radians, sin, cos, asin, sqrt

def haversine_distance_m(lat1, lon1, lat2, lon2):
    """Compute great-circle distance (meters)"""
    rlat1, rlon1, rlat2, rlon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = rlat2 - rlat1
    dlon = rlon2 - rlon1
    a = sin(dlat/2)**2 + cos(rlat1)*cos(rlat2)*sin(dlon/2)**2
    return 6371000 * 2 * asin(np.sqrt(a))  # Earth radius in meters

def compute_features(df):
    """Compute distance, delta time, and speed from raw GPS"""
    df = df.sort_values("timestamp").copy()
    df["prev_lat"] = df["lat"].shift(1)
    df["prev_lon"] = df["lon"].shift(1)
    df["prev_t"] = df["timestamp"].shift(1)

    df["distance_m"] = df.apply(
        lambda r: haversine_distance_m(r["prev_lat"], r["prev_lon"], r["lat"], r["lon"])
        if pd.notna(r["prev_lat"]) else 0, axis=1
    )
    df["delta_t_s"] = (df["timestamp"] - df["prev_t"]).dt.total_seconds().fillna(0)
    df["speed_m_s"] = df["distance_m"] / df["delta_t_s"].replace(0, np.nan)
    df["speed_m_s"] = df["speed_m_s"].fillna(0)
    df["cumulative_distance_m"] = df["distance_m"].cumsum()

    return df.drop(columns=["prev_lat", "prev_lon", "prev_t"])

def remove_outliers(df, max_speed_m_s=35/3.6, max_jump_m=150):
    """Remove unrealistic GPS spikes and recompute features"""
    df = compute_features(df)
    df = df[(df["speed_m_s"] <= max_speed_m_s) & (df["distance_m"] <= max_jump_m)]
    return compute_features(df)
