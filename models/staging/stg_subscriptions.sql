select customer_id, plan, billing_cycle, monthly_price,
       cast(start_date as date) as start_date, cast(churn_date as date) as churn_date
from {{ source('raw', 'raw_subscriptions') }}
