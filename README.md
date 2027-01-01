# UAE Aviation Operations & SATCOM Analytics

A Python and Power BI project that turns live aircraft state data over UAE airspace into an operational-style dashboard. The pipeline retrieves public flight telemetry from the OpenSky Network, derives flight metrics, applies an explicitly simulated SATCOM link-selection model, and presents the resulting snapshot in Power BI.

> **Scope note:** This is an educational analytics prototype, not an air-traffic-control, flight-following, safety-alerting, or operational SATCOM system. Link selection, signal quality, latency, and anomaly flags are rule-based demonstrations rather than measurements or validated operational decisions.

![UAE flight telemetry map](assets/uae-flight-map.png)

## Project at a glance

| Layer | Implementation |
|---|---|
| Data source | OpenSky Network API (OAuth2) |
| Collection and processing | Python, `opensky-api`, Pandas |
| Derived telemetry | Unit conversion, distance from Abu Dhabi, rule-based link selection |
| Storage | Current-snapshot and append-only CSV files |
| Analytics and presentation | Power BI Desktop (PBIP project) |

## Dashboard contents

The report page, **UAE Airspace Operations**, is arranged as an operations overview: five KPI cards (aircraft count, active rule flags, average simulated signal quality, average simulated latency, and latest data timestamp), a UAE aircraft-position map, a SATCOM-link distribution chart, and a flight-operations table.

The KPI measures are calculated from the rows currently loaded into the Power BI model. The report uses Import mode, so refreshing the report is a separate action from the Python polling loop. The Python process polls every 20 seconds; Power BI Desktop must be refreshed manually to load a newer CSV snapshot.

## Processing logic

1. Request aircraft state vectors within the configured UAE bounding box.
2. Ignore records without latitude or longitude.
3. Convert barometric altitude from metres to feet and velocity from metres/second to knots.
4. Calculate great-circle distance from an approximate Abu Dhabi reference coordinate.
5. Apply a deterministic rule to assign a simulated communication-link category.
6. Generate illustrative signal-quality and latency values for the selected category.
7. Apply simple flags for selected emergency squawk codes and a low-altitude/high-speed condition.
8. Write the latest snapshot to `live_uae_telemetry.csv` and append each snapshot to `telemetry_history.csv`.

### Simulated link-selection rules

| Condition (evaluated in order) | Simulated category | Quality | Latency |
|---|---|---:|---:|
| Distance under 120 km and altitude above 3,000 ft | VHF / Ground | 98% | 25 ms |
| Otherwise, distance under 280 km | L-Band SATCOM | 86% | 480 ms |
| Otherwise, speed above 450 kt | Ka-Band SATCOM (High-Speed) | 92% | 620 ms |
| Otherwise | Ka-Band SATCOM (Backup) | 78% | 700 ms |

These fixed values are illustrative outputs of the rule set. They are not real link budgets, signal measurements, or network latency observations.

## Architecture

```mermaid
flowchart LR
    A[OpenSky Network] --> B[Python collector]
    B --> C[Telemetry processing]
    C --> D[Rule-based SATCOM simulation]
    D --> E[Current snapshot CSV]
    D --> F[Historical CSV log]
    E --> G[Power BI semantic model]
    G --> H[Operations dashboard]
```

## Run locally

### Requirements

- Windows, macOS, or Linux with Python 3.10+
- Power BI Desktop for opening and refreshing the report (Windows)
- An OpenSky account and API credentials

### 1. Install Python dependencies

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 2. Add credentials locally

Copy `credentials.example.json` to `credentials.json` in the same folder as `main.py`, then enter your own OpenSky OAuth2 client credentials. **Never commit or share `credentials.json`.** The actual credentials file is intentionally excluded from this project package.

### 3. Start telemetry collection

```bash
python main.py
```

The script writes the two CSV files beside `main.py`. Stop it with `Ctrl+C`. If the API temporarily fails, the script reports the error and continues on the next polling cycle.

### 4. Open the Power BI project

Open `Aviation_Dashboard_Edit.pbip` in Power BI Desktop. The report's current Power Query source was authored against the original local path:

```text
C:\Users\Saher Afzal\Aviation_Dashboard\live_uae_telemetry.csv
```

When opening the project from another folder or computer, update the CSV path in **Home → Transform data → Data source settings** (or edit the `File.Contents(...)` path in the `live_uae_telemetry` query) to point to that folder's `live_uae_telemetry.csv`. Then select **Close & Apply**. This one-time path update is required because Power Query's file source is stored as a local path in the project.

With `main.py` running, use **Home → Refresh** in Power BI Desktop to load the latest snapshot. The Python polling loop does not trigger Power BI refresh automatically.

## Repository structure

```text
Aviation_Dashboard/
├── Aviation_Dashboard_Edit.pbip
├── Aviation_Dashboard_Edit.Report/
├── Aviation_Dashboard_Edit.SemanticModel/
├── main.py
├── requirements.txt
├── credentials.example.json
├── live_uae_telemetry.csv       # sample/current snapshot
├── telemetry_history.csv       # sample history
├── README.md
└── assets/
    └── uae-flight-map.png
```

## Data and modelling limitations

- OpenSky coverage and update availability depend on the source service, account limits, and network conditions.
- The geographic bounding box is an approximate UAE-region filter and does not guarantee complete national airspace coverage.
- The Abu Dhabi coordinate is a reference point for distance calculations, not an aircraft ground station.
- The link-selection thresholds and link metrics are simplified assumptions created for demonstration.
- The anomaly checks are heuristic examples and must not be interpreted as validated safety alerts.
- Power BI uses imported CSV data and requires a manual refresh unless a separate refresh automation is configured.

## Author

**Saher Afzal** · Computer Science

[View the GitHub repository](https://github.com/SaherAfzal/Aviation_Dashboard)
