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
        "humidity": d.get("main", {}).get("humidity"),
        "weather": d.get("weather", [{}])[0].get("main"),
        "wind_speed": d.get("wind", {}).get("speed"),
    }

def enrich_with_weather(df, api_key, interval_minutes=5):
    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"]).dt.tz_localize(timezone.utc)
    df["weather_bin"] = df["timestamp"].dt.floor(f"{interval_minutes}min")

    weather_data = []
    for tbin, group in df.groupby("weather_bin"):
        lat, lon = group["lat"].median(), group["lon"].median()
        w = fetch_weather(lat, lon, api_key)
        w["weather_bin"] = tbin
        weather_data.append(w)

    weather_df = pd.DataFrame(weather_data)
    return df.merge(weather_df, on="weather_bin", how="left").drop(columns=["weather_bin"])
