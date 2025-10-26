import pandas as pd
import numpy as np

def aggregate_stats(df):
    total_dist = df["cumulative_distance_m"].iloc[-1] if not df.empty else 0
    avg_speed = df["speed_m_s"].mean()
    max_speed = df["speed_m_s"].max()
    duration = (df["timestamp"].iloc[-1] - df["timestamp"].iloc[0]).total_seconds()

    return pd.Series({
        "total_distance_km": total_dist / 1000,
        "avg_speed_km_h": avg_speed * 3.6,
        "max_speed_km_h": max_speed * 3.6,
        "duration_h": duration / 3600
    })
