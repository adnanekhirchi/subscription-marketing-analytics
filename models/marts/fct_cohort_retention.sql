with cohorts as (
    select customer_id, cast({{ dbt.date_trunc('month', 'signup_date') }} as date) as cohort_month,
           signup_date, churn_date
    from {{ ref('dim_customer') }}
),
offsets as (
    {% for i in range(0, 13) %}
    select {{ i }} as month_number {% if not loop.last %}union all{% endif %}
    {% endfor %}
)
-- only customers old enough to be observed at month N are counted
select cohort_month, month_number, count(*) as customers,
    sum(case when churn_date is null or churn_date > {{ dbt.dateadd('day', 'month_number * 30', 'signup_date') }} then 1 else 0 end) as retained,
    avg(case when churn_date is null or churn_date > {{ dbt.dateadd('day', 'month_number * 30', 'signup_date') }} then 1.0 else 0 end) as retention_rate
from cohorts cross join offsets
where {{ dbt.dateadd('day', 'month_number * 30', 'signup_date') }} <= cast('{{ var("as_of_date") }}' as date)
group by cohort_month, month_number
