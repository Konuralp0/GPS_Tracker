import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# === PARAMETERS ===
random.seed(42)
np.random.seed(42)

# Center of Heilbronn
BASE_LAT, BASE_LON = 49.142, 9.22
num_points = 600                # ~50 minutes at 5-second intervals
time_interval_s = 5
noise_level = 0.00005           # GPS jitter

# === ROUTE ===
route_coords = [
    (49.1420, 9.2200),  # Innenstadt
    (49.1427, 9.2300),  # Karlstraße east
    (49.1435, 9.2400),  # Bahnhof
    (49.1450, 9.2460),  # Neckarbogen
    (49.1475, 9.2400),  # Experimenta
    (49.1500, 9.2300),  # B39 west
    (49.1480, 9.2200),  # back toward city
    (49.1440, 9.2170),  # Rathausplatz
    (49.1420, 9.2200)   # finish loop
]

# Interpolate smoothly between route points
lats, lons = [], []
for i in range(len(route_coords) - 1):
    lat1, lon1 = route_coords[i]
    lat2, lon2 = route_coords[i + 1]
    for j in np.linspace(0, 1, 75, endpoint=False):
        lats.append(lat1 + (lat2 - lat1) * j)
        lons.append(lon1 + (lon2 - lon1) * j)

# Add random GPS noise
lats = np.array(lats) + np.random.normal(0, noise_level, len(lats))
lons = np.array(lons) + np.random.normal(0, noise_level, len(lons))

# Adjust to num_points
idx = np.linspace(0, len(lats) - 1, num_points).astype(int)
lats = lats[idx]
lons = lons[idx]

# Create timestamps
start_time = datetime(2025, 10, 26, 14, 0, 0)
timestamps = [start_time + timedelta(seconds=i * time_interval_s) for i in range(num_points)]

# Create dataframe (timestamp, lat, lon only)
df = pd.DataFrame({
    "timestamp": timestamps,
    "lat": lats,
    "lon": lons
})

# Save to CSV
df.to_csv("data/gps_raw.csv", index=False)
print("✅ Fake GPS data generated (Heilbronn drive) -> data/gps_raw.csv")
print(df.head())
