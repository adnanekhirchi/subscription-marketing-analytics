select customer_id, cast(signup_date as date) as signup_date, channel
from {{ source('raw', 'raw_customers') }}
