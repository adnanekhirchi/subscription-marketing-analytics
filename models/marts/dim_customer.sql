select c.customer_id, c.signup_date, c.channel, s.plan, s.billing_cycle, s.monthly_price, s.churn_date,
       u.sessions_first_30d, u.support_tickets_first_30d
from {{ ref('stg_customers') }} c
join {{ ref('stg_subscriptions') }} s using (customer_id)
join {{ ref('stg_onboarding_usage') }} u using (customer_id)
