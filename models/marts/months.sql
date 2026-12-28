select distinct cast({{ dbt.date_trunc('month', 'signup_date') }} as date) as month
from {{ ref('dim_customer') }}
