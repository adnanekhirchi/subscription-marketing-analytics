-- CAC, lifetime value (price x margin / monthly churn rate) and LTV:CAC per acquisition channel.
with customers as (
    select channel, count(*) as customers, avg(monthly_price) as arpu_eur,
        sum(case when churn_date is not null then 1 else 0 end) as churned,
        sum({{ dbt.datediff('signup_date', "coalesce(churn_date, cast('" ~ var('as_of_date') ~ "' as date))", 'day') }}) / 30.0 as customer_months
    from {{ ref('dim_customer') }}
    group by channel
),
spend as (select channel, sum(spend_eur) as spend_eur from {{ ref('stg_ad_spend') }} group by channel),
metrics as (
    select c.channel, c.customers, c.arpu_eur, coalesce(s.spend_eur, 0) as spend_eur,
        coalesce(s.spend_eur, 0) / c.customers as cac_eur,
        c.churned / nullif(c.customer_months, 0) as monthly_churn_rate
    from customers c left join spend s on c.channel = s.channel
)
select *,
    arpu_eur * 0.80 / nullif(monthly_churn_rate, 0) as ltv_eur,
    arpu_eur * 0.80 / nullif(monthly_churn_rate, 0) / nullif(cac_eur, 0) as ltv_to_cac,
    cac_eur / nullif(arpu_eur * 0.80, 0) as payback_months
from metrics
