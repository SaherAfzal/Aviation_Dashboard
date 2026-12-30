# UAE Live Aviation Telemetry Dashboard

A small project I built to pull live flight data over UAE airspace using the OpenSky Network API and display it on a map in Power BI.

![UAE Live Flight Map](assets/uae-flight-map.png)

## How it works

- **Data fetching (`main.py`):** Logs in with OAuth2 and checks the OpenSky API every 20 seconds for aircraft inside the UAE bounding box (`22.5°N–26.3°N`, `51.5°E–56.4°E`).
- **CSV export:** Saves each flight's ICAO24, callsign, origin country, coordinates, altitude, velocity, and heading into `live_uae_telemetry.csv`.
- **Dashboard (`Flight_Tracker.pbix`):** Reads from that CSV and plots the flights on a map in Power BI.

## Setup

1. Install the required packages:
   ```bash
   pip install opensky-api pandas
