import requests
import pandas as pd
from datetime import timezone

def fetch_weather(lat, lon, api_key):
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"
    r = requests.get(url, timeout=10)

    if r.status_code != 200:
        return {}

    d = r.json()
    return {
        "temp_C": d.get("main", {}).get("temp"),
        "humidity_pct": d.get("main", {}).get("humidity"),
        "wind_speed_m_s": d.get("wind", {}).get("speed")
    }

def enrich_with_weather(df, api_key, interval_minutes=5):
    df = df.copy()
    df["timestamp"] = df["timestamp"].dt.tz_localize("UTC")

    df["weather_bin"] = df["timestamp"].dt.floor(f"{interval_minutes}min")

    records = []
    for tbin, group in df.groupby("weather_bin"):
        w = fetch_weather(group["lat"].median(), group["lon"].median(), api_key)
        w["weather_bin"] = tbin
        records.append(w)

    return df.merge(pd.DataFrame(records), on="weather_bin", how="left").drop(columns=["weather_bin"])
