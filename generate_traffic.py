import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

np.random.seed(42)

hours = list(range(1, 24))
n_sensors = 20
col_names = [f"sensor_{i+1:02d}" for i in range(n_sensors)]

# Bimodal Gaussian: peaks at hour 8 (morning rush) and hour 17 (evening rush)
def base_count(hour):
    peak1 = np.exp(-0.5 * ((hour - 8) / 1.5) ** 2)
    peak2 = np.exp(-0.5 * ((hour - 17) / 1.5) ** 2)
    signal = 0.04 + peak1 + peak2          # range ~ 0.04 .. 2.04
    return (signal / 2.04) * (5000 - 10) + 10

rows = []
for hour in hours:
    base = base_count(hour)
    sensor_factors = np.random.uniform(0.75, 1.25, n_sensors)
    noise = np.random.normal(1.0, 0.05, n_sensors)
    values = np.clip(base * sensor_factors * noise, 10, 5000).astype(int)
    rows.append(values)

df = pd.DataFrame(rows, index=hours, columns=col_names)
df.index.name = "hour"

df.to_csv("traffic_bigdata.csv")
print("CSV saved: traffic_bigdata.csv")
print(df)

# --- Heatmap ---
fig, ax = plt.subplots(figsize=(16, 9))

sns.heatmap(
    df,
    cmap="YlOrRd",
    linewidths=0.4,
    linecolor="white",
    cbar_kws={"label": "Car count", "shrink": 0.8},
    ax=ax,
)

ax.set_title("Traffic Car Counts by Hour & Sensor\n(peaks at 08:00 and 17:00)",
             fontsize=15, fontweight="bold", pad=14)
ax.set_xlabel("Sensor", fontsize=12)
ax.set_ylabel("Hour of day", fontsize=12)
ax.set_yticklabels(ax.get_yticklabels(), rotation=0)

plt.tight_layout()
plt.savefig("traffic_heatmap.png", dpi=150, bbox_inches="tight")
print("Heatmap saved: traffic_heatmap.png")
