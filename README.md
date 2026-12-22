# Freight operations | Logistics dashboard

[Open the dashboard](https://raskolnikov10884498.github.io/logistics-dashboard/) · [Review the SQL](analysis.sql) · [Explore the sample](logistics_shipments_dataset.csv)

**Which carrier should the operations team review first?** Across 2,000 sample shipments in 2023, 199 carried a Delayed status (9.95%). DHL had the most delays and the highest delayed share, with 39 of 281 shipments (13.88%). Start there and compare similar routes and weights before attributing the difference to carrier performance.

[![Freight dashboard showing monthly volumes, shipment status and carrier comparisons](assets/overview.png)](https://raskolnikov10884498.github.io/logistics-dashboard/)

## Run a weekly review

- **Service** · Amazon Logistics and USPS each recorded 12 losses. Together they account for 24 of 45 losses. Inspect the underlying shipments by destination.
- **Spend** · FedEx had the largest recorded spend ($64,081.99). Review its largest invoices and use the carrier slider to model a hypothetical discount at fixed volume.
- **Reconciliation** · Check 88 distinct records with missing costs, missing delivery dates, reversed dates or zero weight. Select a flag to export the matching rows.

The sample has no promised delivery dates. Status counts cannot establish on-time performance. Currency is assumed to be USD. Recorded spend of $401,911.57 covers 1,959 priced shipments. Their 2,504,749 miles give a weighted cost of $0.16 per mile.

## Run locally

Use Python 3.12 from the repository root.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python build.py
python -m unittest -v
python -m streamlit run app.py
```

GitHub Pages serves [the generated report](docs/index.html) from `main/docs`. Change [web](web/) or the CSV, rebuild and commit the output. The report also opens offline.

Streamlit opens the same sample. **Booking sandbox** seeds 60 generated shipments in a separate local DuckDB file and saves subsequent bookings there. Use fictional details. Login is disabled. Map tiles and custom destination searches require network access. Custom searches go to Nominatim.

[Run the dashboard accessibility and keyboard checks](.github/browser/README.md)
