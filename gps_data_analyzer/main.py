# main.py

import pandas as pd
import matplotlib.pyplot as plt

from gps_cleaning import remove_outliers
from data_aggregation import aggregate_stats
from visualization import (
    plot_speed_over_time,
    plot_speed_histogram,
    plot_cumulative_distance,
    plot_speed_bands,
)

from map_visualization import plot_on_real_map

# 👇 your current file; change if different
CSV_PATH = "data/raw_data.csv"


def main():
    # 1. Load only the correct columns from the messy CSV
    df = pd.read_csv(CSV_PATH, usecols=[0, 1, 2, 3, 4, 5])

    # 2. Rename columns
    df.columns = ["timestamp", "lat", "lon", "speed_kmh", "status", "raw_rmc"]

    print("Head after proper loading:\n", df.head())

    # 3. Parse timestamp
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")

    # 4. Convert to numeric
    df["lat"] = pd.to_numeric(df["lat"], errors="coerce")
    df["lon"] = pd.to_numeric(df["lon"], errors="coerce")
    df["speed_kmh"] = pd.to_numeric(df["speed_kmh"], errors="coerce")

    # 5. Drop invalid rows
    df = df.dropna(subset=["timestamp", "lat", "lon"])

    print("Rows after parsing:", len(df))

    # 6. Compute distances, speeds, cumulative distance
    df = remove_outliers(df)
    print("Rows after feature computation:", len(df))
    print("Head after features:\n", df.head())

    # 7. Aggregate stats
    print("\n=== Trip Summary ===")
    print(aggregate_stats(df))

    # 8. Save cleaned data
    df.to_csv("gps_clean_enriched.csv", index=False)
    print("✅ Cleaned data saved to gps_clean_enriched.csv")

    # If somehow still empty, avoid plotting crashes
    if df.empty:
        print("⚠️ No data left after parsing; skipping plots and map.")
        return

    # 9. Visualizations
    # 8. Visualizations (data-science friendly)
    plot_speed_over_time(df, window_s=30)
    plot_speed_histogram(df)
    plot_cumulative_distance(df)
    plot_speed_bands(df)


    plot_on_real_map(df, output_path="gps_map.html")

    # 10. Additional analyses

    # a) Speed vs distance
    plt.figure()
    plt.scatter(
        df["cumulative_distance_m"] / 1000,
        df["speed_m_s"] * 3.6,
        alpha=0.6,
    )
    plt.xlabel("Distance traveled (km)")
    plt.ylabel("Speed (km/h)")
    plt.title("Speed vs Distance")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

    # b) Speed vs time of day
    df["hour"] = df["timestamp"].dt.hour + df["timestamp"].dt.minute / 60
    plt.figure()
    plt.scatter(
        df["hour"],
        df["speed_m_s"] * 3.6,
        alpha=0.6,
        color="tab:orange",
    )
    plt.xlabel("Time of day (hour)")
    plt.ylabel("Speed (km/h)")
    plt.title("Speed Throughout the Day")
    plt.grid(True)
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
