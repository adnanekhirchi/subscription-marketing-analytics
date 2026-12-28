-- MRR movements per month. A customer is active in a month if they have not churned by the next month start.
with flags as (
    select m.month, c.monthly_price,
        cast({{ dbt.date_trunc('month', 'c.signup_date') }} as date) as signup_month,
        cast({{ dbt.date_trunc('month', 'c.churn_date') }} as date) as churn_month
    from {{ ref('months') }} m
    join {{ ref('dim_customer') }} c on c.signup_date < {{ dbt.dateadd('month', 1, 'm.month') }}
)
select month,
    sum(case when churn_month is null or churn_month > month then monthly_price else 0 end) as mrr_eur,
    sum(case when signup_month = month then monthly_price else 0 end) as new_mrr_eur,
    sum(case when churn_month = month then monthly_price else 0 end) as churned_mrr_eur,
    sum(case when churn_month is null or churn_month > month then 1 else 0 end) as active_customers,
    sum(case when churn_month = month then 1 else 0 end) as churned_customers
from flags
group by month
