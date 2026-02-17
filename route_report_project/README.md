# Route Distance Report Tool (Python + pandas)

A simple tool that reads an ordered list of route stops from a CSV file and generates:
- distance for each route leg (A → B, B → C, ...)
- total route distance
- top longest legs report

---

## Input

Default input file: stops.csv

Required columns:
- stop
- lat
- lon

---

## How to run

Run with default input:

    python route.py

Run with a custom input file:

    python route.py --input my_stops.csv

---

## Output files

After running the script you will get:
- route_results.csv (distance per leg)
- top_longest_legs.csv (top 10 longest legs)
- route_report.txt (human-readable summary)

---

## Geocoding (if you have addresses only)

Use this if your CSV has addresses, not coordinates.

1) Put your addresses into `stops_addresses.csv` with columns: stop, address

2) Run geocoding:

    python geocode.py

This generates `stops_geocoded.csv` with columns: stop, address, lat, lon, status

3) Run the route report using the geocoded file:

    python route.py --input stops_geocoded.csv
