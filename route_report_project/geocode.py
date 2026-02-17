import os
import time
import csv
import requests
import pandas as pd

# IMPORTANT:
# - Be polite to Nominatim: ~1 request per second
# - Use a real User-Agent (with contact email if possible)
USER_AGENT = "route-report-geocoder/1.0 (contact: yes1ghtk@gmail.com)"
SLEEP_SECONDS = 1.1

def nominatim_geocode(address: str):
    """
    Returns (lat, lon, status)
    status: OK / NOT_FOUND / ERROR
    """
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": address,
        "format": "jsonv2",
        "limit": 1
    }
    headers = {"User-Agent": USER_AGENT}

    try:
        r = requests.get(url, params=params, headers=headers, timeout=20)
        r.raise_for_status()
        data = r.json()

        if not data:
            return None, None, "NOT_FOUND"

        lat = float(data[0]["lat"])
        lon = float(data[0]["lon"])
        return lat, lon, "OK"

    except Exception as e:
        print("Geocode ERROR:", address, "|", repr(e))
        return None, None, "ERROR"


def load_cache(cache_path: str) -> dict:
    """
    Cache format: address -> (lat, lon, status)
    """
    cache = {}
    if not os.path.exists(cache_path):
        return cache

    try:
        df = pd.read_csv(cache_path)
        for _, row in df.iterrows():
            addr = str(row["address"])
            cache[addr] = (row.get("lat"), row.get("lon"), row.get("status"))
    except Exception:
        pass
    return cache


def append_to_cache(cache_path: str, address: str, lat, lon, status: str):
    file_exists = os.path.exists(cache_path)
    with open(cache_path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if not file_exists:
            w.writerow(["address", "lat", "lon", "status"])
        w.writerow([address, lat, lon, status])


def main():
    base_dir = os.path.dirname(__file__)
    input_path = os.path.join(base_dir, "stops_addresses.csv")
    output_path = os.path.join(base_dir, "stops_geocoded.csv")
    cache_path = os.path.join(base_dir, "geocode_cache.csv")

    df = pd.read_csv(input_path)

    # Basic validation
    if "stop" not in df.columns or "address" not in df.columns:
        raise ValueError("Input CSV must contain columns: stop, address")

    df["address"] = df["address"].astype(str).str.strip()

    cache = load_cache(cache_path)

    lats = []
    lons = []
    statuses = []

    for address in df["address"].tolist():
        if address in cache and cache[address][2] in ("OK", "NOT_FOUND"):
            lat, lon, status = cache[address]
        else:
            lat, lon, status = nominatim_geocode(address)
            append_to_cache(cache_path, address, lat, lon, status)
            time.sleep(SLEEP_SECONDS)

        lats.append(lat)
        lons.append(lon)
        statuses.append(status)

    out = df.copy()
    out["lat"] = lats
    out["lon"] = lons
    out["status"] = statuses

    out.to_csv(output_path, index=False)
    print("Saved:", output_path)

    # quick stats
    print("OK:", (out["status"] == "OK").sum())
    print("NOT_FOUND:", (out["status"] == "NOT_FOUND").sum())
    print("ERROR:", (out["status"] == "ERROR").sum())


if __name__ == "__main__":
    main()
