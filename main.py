import math
import os
import time
from datetime import datetime, timezone
import pandas as pd
from opensky_api import OpenSkyApi, TokenManager

# Approximate Abu Dhabi reference point for SATCOM distance calc
BASE_LAT, BASE_LON = 24.4539, 54.3773
LIVE_CSV = "live_uae_telemetry.csv"
HISTORY_CSV = "telemetry_history.csv"


def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def intelligent_satcom_select(distance_km, altitude_ft, velocity_kts):
    """Rule-based SATCOM link selector based on range, altitude, and speed."""
    if distance_km < 120 and altitude_ft > 3000:
        return "VHF/Ground", 98, 25
    elif distance_km < 280:
        return "L-Band SATCOM", 86, 480
    elif velocity_kts > 450:
        return "Ka-Band SATCOM (High-Speed)", 92, 620
    else:
        return "Ka-Band SATCOM (Backup)", 78, 700


def check_anomaly(altitude_ft, velocity_kts, squawk):
    if squawk in ("7500", "7600", "7700"):
        return f"EMERGENCY_{squawk}"
    if altitude_ft < 1500 and velocity_kts > 220:
        return "LOW_ALT_HIGH_SPEED"
    return "NORMAL"


def fetch_uae_telemetry():
    print("Initiating secure connection to OpenSky Network...")

    # 1. Authenticate using the mandated OAuth2 credentials
    token_manager = TokenManager.from_json_file("credentials.json")
    api = OpenSkyApi(token_manager=token_manager)

    # 2. Define the UAE bounding box: (min_lat, max_lat, min_lon, max_lon)
    uae_bbox = (22.5, 26.3, 51.5, 56.4)

    try:
        # 3. Pull live state vectors for the specified airspace
        states = api.get_states(bbox=uae_bbox)

        if states and states.states:
            now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
            telemetry_data = []

            for s in states.states:
                if s.latitude is None or s.longitude is None:
                    continue

                alt_ft = round(s.baro_altitude * 3.28084, 1) if s.baro_altitude is not None else 0
                vel_kts = round(s.velocity * 1.94384, 1) if s.velocity is not None else 0
                dist_km = round(haversine_km(BASE_LAT, BASE_LON, s.latitude, s.longitude), 1)
                link, quality, latency = intelligent_satcom_select(dist_km, alt_ft, vel_kts)
                status = check_anomaly(alt_ft, vel_kts, s.squawk)

                # 4. Extract operational + SATCOM variables (keeping original column names)
                telemetry_data.append({
                    "Timestamp_UTC": now,
                    "ICAO24_Address": s.icao24,
                    "Callsign": s.callsign.strip() if s.callsign else "UNKNOWN",
                    "Country_of_Origin": s.origin_country,
                    "Longitude": s.longitude,
                    "Latitude": s.latitude,
                    "Altitude_Baro_m": s.baro_altitude,
                    "Velocity_ms": s.velocity,
                    "Heading_Deg": s.true_track,
                    "Altitude_ft": alt_ft,
                    "Velocity_kts": vel_kts,
                    "Distance_km": dist_km,
                    "SATCOM_Link": link,
                    "Signal_Quality_Pct": quality,
                    "Latency_ms": latency,
                    "Status": status,
                })

            # 5. Structure the data for Power BI
            df = pd.DataFrame(telemetry_data)
            print(f"Success: Tracked {len(df)} live aircraft in UAE airspace.")

            # Export live snapshot (Power BI reads this)
            df.to_csv(LIVE_CSV, index=False)

            # Append to history log
            file_exists = os.path.isfile(HISTORY_CSV)
            df.to_csv(HISTORY_CSV, mode="a", header=not file_exists, index=False)
            print(f"Data exported to {LIVE_CSV} and appended to {HISTORY_CSV}")

        else:
            print("No aircraft detected in the sector at this time.")

    except Exception as e:
        print(f"Data retrieval failed: {e}")


if __name__ == "__main__":
    print("Starting live telemetry streaming... Press Ctrl+C to stop.")
    while True:
        fetch_uae_telemetry()
        time.sleep(20)
