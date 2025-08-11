-- This staging model is the first layer of transformation.
-- It performs basic cleaning, type casting, and renaming of columns
-- from the raw data source.

-- The `source()` function tells dbt to select from a pre-defined raw data source.
-- We will define this source in a separate schema.yml file later.
-- For now, Mage will load data into a table named 'online_retail' in the 'raw_data' schema.
SELECT
    -- Cast columns to their correct data types
    "InvoiceNo" AS invoice_id,
    "StockCode" AS stock_code,
    "Description" AS description,
    "Quantity" AS quantity,
    -- The invoice date is a string, so we cast it to a timestamp
    TO_TIMESTAMP("InvoiceDate", 'MM/DD/YYYY HH24:MI') AS invoice_date,
    "Price" AS unit_price,
    "Customer ID" AS customer_id,
    "Country" AS country

FROM
    {{ source('raw_data', 'online_retail') }}

WHERE
    -- Basic data quality checks
    "Customer ID" IS NOT NULL -- We only care about transactions linked to a customer
    AND "Quantity" > 0       -- Exclude returns/cancellations
    AND "Price" > 0          -- Exclude transactions with no cost