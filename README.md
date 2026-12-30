# UAE Live Aviation Telemetry & SATCOM Dashboard

A small project I built to pull live flight data over UAE airspace using the OpenSky Network API, simulate dynamic SATCOM link selection based on aircraft range and speed, and plot everything in Power BI.

![UAE Live Flight Map & SATCOM Link](assets/uae-flight-map.png)

## How it works

- **Live data fetching (`main.py`):** Logs in with OAuth2 and checks the OpenSky API every 20 seconds for aircraft inside the UAE bounding box (`22.5°N–26.3°N`, `51.5°E–56.4°E`).
- **Aviation units & SATCOM routing:** Converts velocity and altitude to knots and feet, calculates distance from Abu Dhabi, and picks a simulated link (`VHF/Ground`, `L-Band SATCOM`, or `Ka-Band SATCOM`) with estimated signal quality and latency.
- **CSV export & history:** Updates `live_uae_telemetry.csv` for Power BI, flags emergency squawks (`7500`, `7600`, `7700`) or unusual low-altitude high-speed flights, and appends snapshots to `telemetry_history.csv`.
- **Dashboard (`Flight_Tracker.pbix`):** Reads from the live CSV and plots aircraft color-coded by their active SATCOM link.

## Setup

1. Install the required packages:
   ```bash
   python -m pip install pandas requests
   python -m pip install git+[https://github.com/openskynetwork/opensky-api.git#subdirectory=python](https://github.com/openskynetwork/opensky-api.git#subdirectory=python)
