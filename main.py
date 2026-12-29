from opensky_api import OpenSkyApi, TokenManager
import pandas as pd
import time

def fetch_uae_telemetry():
    print("Initiating secure connection to OpenSky Network...")
    
    # 1. Authenticate using the mandated OAuth2 credentials
    # Ensure credentials.json is in your working directory
    token_manager = TokenManager.from_json_file("credentials.json")
    api = OpenSkyApi(token_manager=token_manager)
    
    # 2. Define the UAE bounding box: (min_lat, max_lat, min_lon, max_lon)
    uae_bbox = (22.5, 26.3, 51.5, 56.4)
    
    try:
        # 3. Pull live state vectors for the specified airspace
        states = api.get_states(bbox=uae_bbox)
        
        if states and states.states:
            telemetry_data = []
            
            for s in states.states:
                # 4. Extract only the critical operational variables
                telemetry_data.append({
                    "ICAO24_Address": s.icao24,
                    "Callsign": s.callsign.strip() if s.callsign else "UNKNOWN",
                    "Country_of_Origin": s.origin_country,
                    "Longitude": s.longitude,
                    "Latitude": s.latitude,
                    "Altitude_Baro_m": s.baro_altitude,
                    "Velocity_ms": s.velocity,
                    "Heading_Deg": s.true_track
                })
                
            # 5. Structure the data for your visualization tool
            df = pd.DataFrame(telemetry_data)
            print(f"Success: Tracked {len(df)} live aircraft in UAE airspace.")
            
            # Export to a CSV (PowerBI/Tableau can read this and refresh automatically)
            df.to_csv("live_uae_telemetry.csv", index=False)
            print("Data exported to live_uae_telemetry.csv")
            
        else:
            print("No aircraft detected in the sector at this time.")
            
    except Exception as e:
        print(f"Data retrieval failed: {e}")

if __name__ == "__main__":
    print("Starting live telemetry streaming... Press Ctrl+C to stop.")
    while True:
        fetch_uae_telemetry()
        # OpenSky limits unauthenticated/standard users to a certain number of credits per day.
        # Pausing for 20 seconds keeps your data fresh while staying safely within limits.
        time.sleep(20)