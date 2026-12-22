-- Run from the repository root using DuckDB.
CREATE OR REPLACE TEMP VIEW freight AS
SELECT *, Cost::DECIMAL(15,2) AS charge
FROM read_csv_auto('logistics_shipments_dataset.csv');

SELECT count(*) AS shipments, count(charge) AS priced, sum(charge) AS spend,
       sum(Distance_miles) FILTER (WHERE charge IS NOT NULL) AS priced_miles,
       round(spend / priced_miles, 2) AS cost_per_mile,
       countif(Status = 'Delayed') AS delayed,
       countif(charge IS NULL OR Delivery_Date IS NULL OR
               Delivery_Date < Shipment_Date OR Weight_kg = 0) AS flagged
FROM freight;

SELECT Carrier, count(*) AS shipments, countif(Status = 'Delayed') AS delayed,
       round(100.0 * delayed / shipments, 2) AS delayed_pct,
       countif(Status = 'Lost') AS lost, sum(charge) AS spend,
       count(*) - count(charge) AS missing_costs
FROM freight
GROUP BY Carrier ORDER BY delayed DESC, Carrier;

SELECT Origin_Warehouse, Destination, count(*) AS shipments,
       countif(Status = 'Delayed') AS delayed, sum(charge) AS spend
FROM freight
GROUP BY Origin_Warehouse, Destination
ORDER BY shipments DESC, delayed DESC, Origin_Warehouse, Destination LIMIT 10;
