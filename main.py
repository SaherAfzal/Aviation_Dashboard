"""Collect UAE flight telemetry and append a local history log.

OpenSky credentials must be stored locally in credentials.json beside this script.
The credentials file is intentionally excluded from version control and project exports.
"""

import math
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from opensky_api import OpenSkyApi, TokenManager

BASE_DIR = Path(__file__).resolve().parent
BASE_LAT, BASE_LON = 24.4539, 54.3773  # Abu Dhabi reference point
CREDENTIALS_FILE = BASE_DIR / "credentials.json"
LIVE_CSV = BASE_DIR / "live_uae_telemetry.csv"
HISTORY_CSV = BASE_DIR / "telemetry_history.csv"
POLL_INTERVAL_SECONDS = 20
UAE_BBOX = (22.5, 26.3, 51.5, 56.4)  # min lat, max lat, min lon, max lon


def haversine_km(lat1, lon1, lat2, lon2):
    """Calculate great-circle distance in kilometres."""
    earth_radius_km = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    return earth_radius_km * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def intelligent_satcom_select(distance_km, altitude_ft, velocity_kts):
    """Return a rule-based simulated link, signal score, and latency estimate."""
    if distance_km < 120 and altitude_ft > 3000:
        return "VHF/Ground", 98, 25
    if distance_km < 280:
        return "L-Band SATCOM", 86, 480
    if velocity_kts > 450:
        return "Ka-Band SATCOM (High-Speed)", 92, 620
    return "Ka-Band SATCOM (Backup)", 78, 700


def check_anomaly(altitude_ft, velocity_kts, squawk):
    """Apply simple demonstration rules; this is not an aviation safety system."""
    if squawk in ("7500", "7600", "7700"):
        return f"EMERGENCY_{squawk}"
    if altitude_ft < 1500 and velocity_kts > 220:
        return "LOW_ALT_HIGH_SPEED"
    return "NORMAL"


def fetch_uae_telemetry(api):
    """Fetch one snapshot and write both current and historical CSV outputs."""
    states = api.get_states(bbox=UAE_BBOX)
    if not states or not states.states:
        print("No aircraft detected in the sector at this time.")
        return

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    telemetry_data = []

    for state in states.states:
        if state.latitude is None or state.longitude is None:
            continue

        altitude_ft = (
            round(state.baro_altitude * 3.28084, 1)
            if state.baro_altitude is not None else 0
        )
        velocity_kts = (
            round(state.velocity * 1.94384, 1)
            if state.velocity is not None else 0
        )
        distance_km = round(
            haversine_km(BASE_LAT, BASE_LON, state.latitude, state.longitude), 1
        )
        link, quality, latency = intelligent_satcom_select(
            distance_km, altitude_ft, velocity_kts
        )
        status = check_anomaly(altitude_ft, velocity_kts, state.squawk)

        telemetry_data.append({
            "Timestamp_UTC": timestamp,
            "ICAO24_Address": state.icao24,
            "Callsign": state.callsign.strip() if state.callsign else "UNKNOWN",
            "Country_of_Origin": state.origin_country,
            "Longitude": state.longitude,
            "Latitude": state.latitude,
            "Altitude_Baro_m": state.baro_altitude,
            "Velocity_ms": state.velocity,
            "Heading_Deg": state.true_track,
            "Altitude_ft": altitude_ft,
            "Velocity_kts": velocity_kts,
            "Distance_km": distance_km,
            "SATCOM_Link": link,
            "Signal_Quality_Pct": quality,
            "Latency_ms": latency,
            "Status": status,
        })

    if not telemetry_data:
        print("Aircraft were returned, but none had usable position coordinates.")
        return

    dataframe = pd.DataFrame(telemetry_data)
    dataframe.to_csv(LIVE_CSV, index=False)
    dataframe.to_csv(
        HISTORY_CSV, mode="a", header=not HISTORY_CSV.exists(), index=False
    )
    print(f"Success: tracked {len(dataframe)} aircraft in UAE airspace.")
    print(f"Updated {LIVE_CSV.name} and appended to {HISTORY_CSV.name}.")


def main():
    print("Starting UAE aviation telemetry. Press Ctrl+C to stop.")
    if not CREDENTIALS_FILE.is_file():
        raise FileNotFoundError(
            f"Missing {CREDENTIALS_FILE.name}. Create it beside main.py "
            "using credentials.example.json and add your own OpenSky credentials."
        )

    token_manager = TokenManager.from_json_file(str(CREDENTIALS_FILE))
    api = OpenSkyApi(token_manager=token_manager)

    try:
        while True:
            try:
                print("Connecting to OpenSky Network...")
                fetch_uae_telemetry(api)
            except Exception as error:  # keep the monitor alive after transient API errors
                print(f"Telemetry retrieval failed: {error}")
            time.sleep(POLL_INTERVAL_SECONDS)
    except KeyboardInterrupt:
        print("\nTelemetry collection stopped.")


if __name__ == "__main__":
    main()
