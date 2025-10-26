import pandas as pd
import matplotlib.pyplot as plt
from gps_cleaning import remove_outliers
from weather_fetch import enrich_with_weather
from data_aggregation import aggregate_stats
from visualization import plot_speed_over_time, plot_path
from map_visualization import plot_on_real_map

CSV_PATH = "data/gps_raw.csv"
OPENWEATHER_API_KEY = "739ff4fd481b22a378e4153e8bcd0419"

def main():
    # 1️⃣ Load raw GPS data
    df = pd.read_csv(CSV_PATH)
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df = df.dropna(subset=["timestamp", "lat", "lon"])

    # 2️⃣ Clean and compute speed
    df = remove_outliers(df)

    # 3️⃣ Optional: Enrich with weather data
    if OPENWEATHER_API_KEY != "YOUR_API_KEY_HERE":
        df = enrich_with_weather(df, OPENWEATHER_API_KEY)
    else:
        print("⚠️ No weather API key. Skipping weather enrichment.")

    # 4️⃣ Aggregate stats
    print("\n=== Summary ===")
    print(aggregate_stats(df))

    # 5️⃣ Save cleaned/enriched data
    df.to_csv("data/gps_clean_enriched.csv", index=False)
    print("✅ Cleaned data saved -> data/gps_clean_enriched.csv")

    # 6️⃣ Visualize
    plot_speed_over_time(df)
    plot_path(df)
    plot_on_real_map(df)

    # 7️⃣ --- ADDITIONAL INSIGHTFUL ANALYSES ---

    # a) Speed vs Distance
    plt.figure()
    plt.scatter(df["cumulative_distance_m"] / 1000, df["speed_m_s"] * 3.6, alpha=0.6)
    plt.xlabel("Distance Traveled (km)")
    plt.ylabel("Speed (km/h)")
    plt.title("Speed vs Distance")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

    # b) Speed vs Time of Day
    df["hour"] = df["timestamp"].dt.hour + df["timestamp"].dt.minute / 60
    plt.figure()
    plt.scatter(df["hour"], df["speed_m_s"] * 3.6, alpha=0.6, color="tab:orange")
    plt.xlabel("Time of Day (hour)")
    plt.ylabel("Speed (km/h)")
    plt.title("Speed Throughout the Day")
    plt.grid(True)
    plt.tight_layout()
    plt.show()

    # c) Optional: Weather Correlation (only if enough data exists)
    weather_cols = [c for c in ["temp_C", "humidity_pct", "wind_speed_m_s"] if c in df.columns]
    if weather_cols:
        corr = df[["speed_m_s"] + weather_cols].corr()
        print("\n=== Weather Correlation Matrix ===")
        print(corr)
    else:
        print("ℹ️ No weather columns available for correlation.")

if __name__ == "__main__":
    main()