import folium
import pandas as pd
from folium.plugins import HeatMap
import branca.colormap as bcm


def add_stop_heatmap(df: pd.DataFrame, m: folium.Map):
    """
    Add a heatmap layer for locations where speed < 2 km/h (basically standing still).
    """
    stops = df[df["speed_m_s"] * 3.6 < 2][["lat", "lon"]]
    if not stops.empty:
        HeatMap(
            stops.values.tolist(),
            radius=10,
            blur=20,
            min_opacity=0.35,
            name="Standstill Heatmap",
        ).add_to(m)


def plot_on_real_map(df: pd.DataFrame, output_path="gps_map.html"):
    """
    Plot GPS trajectory on OpenStreetMap using Google Maps–style traffic colors:

      - Green: fast / free-flow
      - Yellow: medium
      - Orange: slower
      - Red: heavy traffic
      - Dark red: very slow / stop & go
    """
    if df.empty:
        print("⚠️ Cannot generate map: dataframe is empty.")
        return

    # Center map on the mean coordinate
    m = folium.Map(
        location=[df["lat"].mean(), df["lon"].mean()],
        zoom_start=13,
        tiles="OpenStreetMap",
    )

    # Speed in km/h
    speeds_kmh = df["speed_m_s"] * 3.6

    # Reasonable range for city/highway mix
    vmin = 0
    vmax = 60  # you can change to 60 if you prefer

    # IMPORTANT: low value (vmin) = dark red, high value (vmax) = green
    color_scale = bcm.LinearColormap(
        colors=[
            "#b30000",  # dark red  (very slow)
            "#ff3300",  # red       (slow)
            "#ff9900",  # orange    (moderate)
            "#ffff00",  # yellow    (okay)
            "#00b300",  # green     (fast / free-flow)
        ],
        vmin=vmin,
        vmax=vmax,
    )
    color_scale.caption = "Speed (km/h) — Google Traffic Style"

    # Draw color-coded route
    for i in range(1, len(df)):
        p1 = [df.iloc[i - 1]["lat"], df.iloc[i - 1]["lon"]]
        p2 = [df.iloc[i]["lat"], df.iloc[i]["lon"]]

        s = float(speeds_kmh.iloc[i])
        s_clipped = max(vmin, min(vmax, s))  # clamp into [vmin, vmax]
        color = color_scale(s_clipped)

        folium.PolyLine(
            [p1, p2],
            color=color,
            weight=6,
            opacity=0.95,
        ).add_to(m)

    # Start/End markers
    folium.Marker(
        [df.iloc[0]["lat"], df.iloc[0]["lon"]],
        tooltip="Start",
        icon=folium.Icon(color="green"),
    ).add_to(m)

    folium.Marker(
        [df.iloc[-1]["lat"], df.iloc[-1]["lon"]],
        tooltip="End",
        icon=folium.Icon(color="red"),
    ).add_to(m)

    # Standstill heatmap (optional layer)
    add_stop_heatmap(df, m)

    # Legend + layer control
    color_scale.add_to(m)
    folium.LayerControl().add_to(m)

    m.save(output_path)
    print(f"✅ Traffic-style map saved to {output_path}")
