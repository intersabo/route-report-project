# Simple Python script to calculate distances between cities
# using geographic coordinates (latitude and longitude)
import csv
import math
import os


def calculate_distance(city_a, city_b):
    lat1 = float(city_a["lat"])
    lon1 = float(city_a["lon"])
    lat2 = float(city_b["lat"])
    lon2 = float(city_b["lon"])

    R = 6371  # Earth radius in km

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = math.sin(dlat / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c


# Load cities from CSV
base_dir = os.path.dirname(__file__)
file_path = os.path.join(base_dir, "cities.csv")

cities = []
results = []

with open(file_path, newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    for row in reader:
        cities.append(row)

# Calculate distances between consecutive cities
for i in range(len(cities) - 1):
    city1 = cities[i]
    city2 = cities[i + 1]

    distance = calculate_distance(city1, city2)

    print(
        f"Distance from {city1['city']} to {city2['city']}: "
        f"{distance:.2f} km"
    )
    results.append({
        "from_city": city1["city"],
        "to_city": city2["city"],
        "distance_km": round(distance, 2)
    })
import csv

with open("travel_results.csv", "w", newline="", encoding="utf-8") as file:
    fieldnames = ["from_city", "to_city", "distance_km"]
    writer = csv.DictWriter(file, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerows(results)

print("\nResults saved to travel_results.csv")
