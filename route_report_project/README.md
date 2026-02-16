# Route Distance Report Tool

Reads a CSV file with ordered route stops (lat/lon) and generates:
- route_results.csv (distance per leg)
- route_report.txt (total route distance summary)

## Input
stops.csv with columns: stop, lat, lon

## Run
    python route.py
