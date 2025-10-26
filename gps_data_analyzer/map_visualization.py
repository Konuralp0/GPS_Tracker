import folium
import numpy as np
import matplotlib
import matplotlib.cm as cm
from folium.plugins import HeatMap

def add_stop_heatmap(df, map_obj):
    """
    Add a heatmap layer showing where the vehicle stopped or slowed significantly.
    """
    stop_points = df[df["speed_m_s"] < 0.5][["lat", "lon"]]
    if not stop_points.empty:
        HeatMap(stop_points.values.tolist(),
                radius=10, blur=15, min_opacity=0.5,
                name="Stop Density").add_to(map_obj)

def plot_on_real_map(df, output_path="data/gps_map.html"):
    """
    Plots the GPS path on a real-world OpenStreetMap background.
    The path is color-coded by speed (blue=slow, red=fast),
    and includes a heatmap of stop locations.
    """
    # Initialize map centered on average coordinates
    m = folium.Map(
        location=[df["lat"].mean(), df["lon"].mean()],
        zoom_start=14,
        tiles="OpenStreetMap"
    )

    # Normalize speeds for color mapping
    speeds = df["speed_m_s"] * 3.6  # convert to km/h
    norm = matplotlib.colors.Normalize(vmin=speeds.min(), vmax=speeds.max())
    cmap = cm.get_cmap("plasma")

    # Draw color-coded route
    for i in range(1, len(df)):
        p1 = [df.iloc[i - 1]["lat"], df.iloc[i - 1]["lon"]]
        p2 = [df.iloc[i]["lat"], df.iloc[i]["lon"]]
        color = matplotlib.colors.to_hex(cmap(norm(speeds.iloc[i])))
        folium.PolyLine([p1, p2], color=color, weight=5, opacity=0.8).add_to(m)

    # Add start and end markers
    folium.Marker(
        [df.iloc[0]["lat"], df.iloc[0]["lon"]],
        tooltip="Start",
        icon=folium.Icon(color="green")
    ).add_to(m)

    folium.Marker(
        [df.iloc[-1]["lat"], df.iloc[-1]["lon"]],
        tooltip="End",
        icon=folium.Icon(color="red")
    ).add_to(m)

    # Add stop density heatmap
    add_stop_heatmap(df, m)

    # Add layer control (to toggle heatmap)
    folium.LayerControl().add_to(m)

    # Save map
    m.save(output_path)
    print(f"✅ Interactive map saved to {output_path}")
