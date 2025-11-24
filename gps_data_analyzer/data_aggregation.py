# data_aggregation.py

import pandas as pd


def aggregate_stats(df: pd.DataFrame) -> pd.Series:
    """
    Compute basic KPIs for one trip.
    """
    if df.empty:
        return pd.Series({
            "total_distance_km": 0.0,
            "duration_minutes": 0.0,
            "avg_speed_kmh": 0.0,
            "max_speed_kmh": 0.0,
        })

    total_distance_m = df["cumulative_distance_m"].iloc[-1]
    duration_s = (df["timestamp"].iloc[-1] - df["timestamp"].iloc[0]).total_seconds()
    avg_speed_m_s = df["speed_m_s"].mean()
    max_speed_m_s = df["speed_m_s"].max()

    return pd.Series({
        "total_distance_km": total_distance_m / 1000,
        "duration_minutes": duration_s / 60,
        "avg_speed_kmh": avg_speed_m_s * 3.6,
        "max_speed_kmh": max_speed_m_s * 3.6,
    })
