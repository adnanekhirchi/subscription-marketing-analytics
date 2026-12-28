select * from {{ ref('dim_customer') }} where churn_date <= signup_date
