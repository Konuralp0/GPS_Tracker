# visualization.py

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np


def _check_df(df: pd.DataFrame, cols):
    """Internal helper to avoid crashes when columns are missing."""
    if df.empty:
        print("⚠️ DataFrame is empty, skipping plot.")
        return False
    missing = [c for c in cols if c not in df.columns]
    if missing:
        print(f"⚠️ Missing columns {missing}, skipping plot.")
        return False
    return True


def plot_speed_over_time(df: pd.DataFrame, window_s: int = 30):
    """
    Plot speed (km/h) over time with a rolling average to smooth noise.

    window_s: rolling window size in seconds (e.g. 30s).
    """
    if not _check_df(df, ["timestamp", "speed_m_s"]):
        return

    df = df.sort_values("timestamp").copy()
    speed_kmh = df["speed_m_s"] * 3.6

    # Rolling mean over time-based window
    s = speed_kmh.copy()
    s.index = df["timestamp"]
    rolling = s.rolling(f"{window_s}S").mean()

    plt.figure(figsize=(10, 4))
    plt.plot(df["timestamp"], speed_kmh, alpha=0.3, label="Instant speed")
    plt.plot(df["timestamp"], rolling, linewidth=2, label=f"Rolling mean ({window_s}s)")
    plt.xlabel("Time")
    plt.ylabel("Speed (km/h)")
    plt.title("Speed over Time (smoothed)")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()


def plot_speed_histogram(df: pd.DataFrame):
    """
    Show distribution of speeds (km/h) with mean and median markers.
    """
    if not _check_df(df, ["speed_m_s"]):
        return

    speeds = df["speed_m_s"] * 3.6
    speeds = speeds.replace([np.inf, -np.inf], np.nan).dropna()

    plt.figure(figsize=(8, 4))
    plt.hist(speeds, bins=30, alpha=0.7, edgecolor="black")
    plt.xlabel("Speed (km/h)")
    plt.ylabel("Frequency")
    plt.title("Speed Distribution")

    mean = speeds.mean()
    median = speeds.median()
    plt.axvline(mean, color="red", linestyle="--", label=f"Mean: {mean:.1f}")
    plt.axvline(median, color="green", linestyle="--", label=f"Median: {median:.1f}")

    plt.legend()
    plt.grid(True, axis="y", alpha=0.3)
    plt.tight_layout()
    plt.show()


def plot_cumulative_distance(df: pd.DataFrame):
    """
    Plot cumulative distance over time to show progress along the route.
    """
    if not _check_df(df, ["timestamp", "cumulative_distance_m"]):
        return

    plt.figure(figsize=(8, 4))
    plt.plot(df["timestamp"], df["cumulative_distance_m"] / 1000.0)
    plt.xlabel("Time")
    plt.ylabel("Cumulative Distance (km)")
    plt.title("Cumulative Distance over Time")
    plt.grid(True)
    plt.tight_layout()
    plt.show()


def plot_speed_bands(df: pd.DataFrame):
    """
    Show how much time you spend in different speed ranges.
    This is a nice 'driving profile' plot.

    Bands example (km/h):
      0–1      : standstill
      1–20     : heavy traffic / slow
      20–40    : city traffic
      40–60    : flowing
      >60      : fast sections
    """
    if not _check_df(df, ["speed_m_s", "delta_t_s"]):
        return

    speeds = df["speed_m_s"] * 3.6
    dt = df["delta_t_s"].fillna(0)

    # time (seconds) in each band
    bands = [
        ("0–1",      (speeds < 1)),
        ("1–20",     (speeds >= 1) & (speeds < 20)),
        ("20–40",    (speeds >= 20) & (speeds < 40)),
        ("40–60",    (speeds >= 40) & (speeds < 60)),
        (">=60",     (speeds >= 60)),
    ]

    labels = []
    minutes = []
    for label, mask in bands:
        time_s = dt[mask].sum()
        labels.append(label)
        minutes.append(time_s / 60.0)

    plt.figure(figsize=(6, 4))
    plt.bar(labels, minutes)
    plt.xlabel("Speed band (km/h)")
    plt.ylabel("Time spent (minutes)")
    plt.title("Time Spent in Speed Bands")
    plt.grid(True, axis="y", alpha=0.3)
    plt.tight_layout()
    plt.show()
def plot_gps_signal(df: pd.DataFrame):
    """
    Visualize GPS signal stability over time (0 = bad, 1 = good).
    """
    if not _check_df(df, ["timestamp", "gps_signal"]):
        return

    plt.figure(figsize=(10, 4))
    plt.plot(df["timestamp"], df["gps_signal"], color="purple")
    plt.ylim(0, 1)
    plt.xlabel("Time")
    plt.ylabel("GPS Signal Quality (0–1)")
    plt.title("GPS Signal Stability Over Time")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

def plot_raw_coordinates(df: pd.DataFrame):
    """
    Simple raw GPS coordinate plot.
    No speed, no colors, no nothing — just lat/lon.
    Useful for comparing the GPS geometry with the map.
    """
    if not _check_df(df, ["lat", "lon"]):
        return

    plt.figure(figsize=(6, 8))
    plt.scatter(
        df["lon"],
        df["lat"],
        s=6,
        color="black",
        alpha=0.7,
    )
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    plt.title("Raw GPS Coordinate Plot")
    ax = plt.gca()
    ax.set_aspect("equal", "box")   # ensures no distortion
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()
