import os
import math
import pandas as pd
import argparse

parser = argparse.ArgumentParser(description="Route Distance Report Tool")
parser.add_argument("--input", type=str, default="stops.csv", help="Input CSV filename")
args = parser.parse_args()

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371
    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

base_dir = os.path.dirname(__file__)
input_path = os.path.join(base_dir, args.input)

df = pd.read_csv(input_path)

# Safe numeric conversion
df["lat"] = pd.to_numeric(df["lat"], errors="coerce")
df["lon"] = pd.to_numeric(df["lon"], errors="coerce")

# Mark invalid
df["status"] = "OK"
df.loc[df["lat"].isna() | df["lon"].isna(), "status"] = "ERROR"

# Build route legs (A->B, B->C, ...)
legs = []
total_km = 0.0

for i in range(len(df) - 1):
    a = df.iloc[i]
    b = df.iloc[i + 1]

    if a["status"] != "OK" or b["status"] != "OK":
        legs.append({
            "from_stop": a["stop"],
            "to_stop": b["stop"],
            "distance_km": None,
            "status": "ERROR"
        })
        continue

    dist = haversine_km(a["lat"], a["lon"], b["lat"], b["lon"])
    dist = round(dist, 2)
    total_km += dist

    legs.append({
        "from_stop": a["stop"],
        "to_stop": b["stop"],
        "distance_km": dist,
        "status": "OK"
    })

legs_df = pd.DataFrame(legs)
top_path = os.path.join(base_dir, "top_longest_legs.csv")

legs_df["distance_km_num"] = pd.to_numeric(legs_df["distance_km"], errors="coerce")
top_df = legs_df.sort_values("distance_km_num", ascending=False).head(10)
top_df.to_csv(top_path, index=False)

# Save outputs
results_path = os.path.join(base_dir, "route_results.csv")
report_path = os.path.join(base_dir, "route_report.txt")

legs_df.to_csv(results_path, index=False)

report_lines = []
report_lines.append("ROUTE DISTANCE REPORT")
report_lines.append("=====================")
report_lines.append(f"Total stops: {len(df)}")
report_lines.append(f"Total legs: {len(legs_df)}")
report_lines.append(f"Total distance (km): {total_km:.2f}")

ok_legs = legs_df[legs_df["status"] == "OK"]
avg_km = ok_legs["distance_km_num"].mean() if not ok_legs.empty else 0.0
report_lines.append(f"Average leg (km): {avg_km:.2f}")

report_lines.append("")
report_lines.append("Legs:")
for _, row in legs_df.iterrows():
    report_lines.append(f"- {row['from_stop']} -> {row['to_stop']}: {row['distance_km']} km ({row['status']})")

with open(report_path, "w", encoding="utf-8") as f:
    f.write("\n".join(report_lines))


print("Saved: route_results.csv")
print("Saved: route_report.txt")
print(f"Total distance: {total_km:.2f} km")
