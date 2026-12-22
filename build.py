"""Build a self-contained public preview from the versioned shipment CSV only."""
import csv
import json
import re
from datetime import date
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "logistics_shipments_dataset.csv"
FIELDS = ["Shipment_ID", "Origin_Warehouse", "Destination", "Carrier", "Shipment_Date",
          "Delivery_Date", "Weight_kg", "Cost", "Status", "Distance_miles", "Transit_Days"]
FLAGS = ["Missing cost", "Missing delivery date", "Delivery before dispatch", "Zero weight"]


def load():
    with SOURCE.open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != FIELDS:
            raise ValueError("Unexpected shipment columns")
        rows = []
        seen = set()
        for row in reader:
            key, hub, city, carrier, sent, end, kg, amount, status, miles, days = (row[f] for f in FIELDS)
            if not re.fullmatch(r"SH[0-9]+", key) or key in seen:
                raise ValueError("Missing or duplicate shipment identifier")
            seen.add(key)
            for label in (city, carrier, status, hub):
                if not re.fullmatch(r"[A-Za-z][A-Za-z _]+", label):
                    raise ValueError("Unexpected category")
            start = date.fromisoformat(sent)
            finish = date.fromisoformat(end) if end else None
            cents = Decimal(amount) * 100 if amount else None
            if cents is not None and (cents < 0 or cents != int(cents)):
                raise ValueError("Expected nonnegative costs in cents")
            if start.year != 2023 or int(miles) <= 0 or float(kg) < 0 or int(days) < 0:
                raise ValueError("Check year, weight, transit or distance")
            flags = [label for label, flag in zip(FLAGS, (
                cents is None, not end, finish and finish < start, float(kg) == 0)) if flag]
            rows.append(dict(id=key, hub=hub.removeprefix("Warehouse_"), city=city, carrier=carrier,
                             sent=sent, end=end, kg=float(kg), cents=None if cents is None else int(cents),
                             status=status, miles=int(miles), days=int(days), flags=flags))
    return rows


def build():
    web = ROOT / "web"
    return ((web / "index.html").read_text()
            .replace("/*STYLE*/", (web / "style.css").read_text())
            .replace("/*CODE*/", (web / "app.js").read_text())
            .replace("__RECORDS__", json.dumps(load(), separators=(",", ":"), allow_nan=False))
            .replace("__FLAGS__", json.dumps(FLAGS)))


if __name__ == "__main__":
    (ROOT / "docs/index.html").write_text(build())
