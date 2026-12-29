\# UAE Live Aviation Telemetry Dashboard



A real-time flight monitoring pipeline that streams live aircraft state vectors across UAE airspace using the OpenSky Network API and visualizes them in Power BI.



\## Features

\- \*\*Live Data Ingestion (`main.py`):\*\* Authenticates via OAuth2 and polls OpenSky Network every 20 seconds within the UAE bounding box (`22.5°N–26.3°N`, `51.5°E–56.4°E`).

\- \*\*Telemetry Export:\*\* Extracts ICAO24, callsign, origin country, coordinates, barometric altitude, velocity, and heading into `live\_uae\_telemetry.csv`.

\- \*\*Interactive Dashboard:\*\* Power BI report (`.pbix`) connected to the live CSV for visualization.



\## Setup

1\. Install dependencies:

&#x20;  ```bash

&#x20;  pip install opensky-api pandas



