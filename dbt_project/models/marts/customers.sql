-- This model aggregates the transactional data to the customer level,
-- calculating key Recency, Frequency, and Monetary (RFM) metrics.
-- This table will be the primary input for our machine learning models.

-- We use a Common Table Expression (CTE) to first calculate total price for each transaction
with retail_data as (
    select
        customer_id,
        invoice_id,
        invoice_date,
        (quantity * unit_price) as total_price
    from {{ ref('stg_online_retail') }} -- `ref()` selects from another dbt model
),

-- Another CTE to calculate RFM metrics for each customer
customer_metrics as (
    select
        customer_id,

        -- Recency: Days since the last purchase
        -- We get the most recent invoice date for the whole dataset to calculate recency from a fixed point.
        (select max(invoice_date) from retail_data) - max(invoice_date) as recency,

        -- Frequency: Total number of distinct invoices (purchases)
        count(distinct invoice_id) as frequency,

        -- Monetary: Total amount spent by the customer
        sum(total_price) as monetary

    from retail_data
    group by 1 -- Group by customer_id
)

-- Final SELECT statement to output the customer table
select
    customer_id,
    recency,
    frequency,
    monetary
from customer_metrics
