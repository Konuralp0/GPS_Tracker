import matplotlib.pyplot as plt

def plot_speed_over_time(df):
    plt.figure()
    plt.plot(df["timestamp"], df["speed_m_s"] * 3.6)
    plt.xlabel("Time")
    plt.ylabel("Speed (km/h)")
    plt.title("Speed over Time")
    plt.grid(True)
    plt.show()

def plot_path(df):
    plt.figure()
    sc = plt.scatter(df["lon"], df["lat"], c=df["speed_m_s"] * 3.6, s=10)
    plt.colorbar(sc, label="Speed (km/h)")
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    plt.title("GPS Path")
    plt.show()
