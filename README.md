# Freight operations | Logistics dashboard

Which carriers and destinations account for shipment cost and delays? Filter the shipment register, inspect routes on a map and use the booking form to see a new record enter the dashboard.

<img width="1423" height="807" alt="Screenshot 2026-08-25 at 6 35 38 AM" src="https://github.com/user-attachments/assets/eec112b6-3e45-47e3-a667-248672ee6482" />
## Run locally

Use Python 3.12. From a terminal on macOS or Linux, run

```bash
git clone https://github.com/RASKOLNIKOV10884498/logistics-dashboard.git
cd logistics-dashboard
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## How the demo works

On first launch the app seeds 60 generated shipments in `freight_ops.duckdb` beside the app. Bookings persist locally across sessions. Restarting the app reuses the existing records. The database and its write-ahead log are ignored by Git.

The separate [shipment CSV](logistics_shipments_dataset.csv) has a different schema and is available for independent analysis. It does not populate the dashboard. Generated distances, delivery times and costs illustrate the workflow. Map tiles and custom destination lookup require internet access.

Run this demo locally. Login is disabled by default. Use fictional booking details.
