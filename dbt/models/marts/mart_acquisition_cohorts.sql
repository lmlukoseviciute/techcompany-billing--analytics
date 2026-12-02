-- First 30 days only, evaluated on fully observed signup cohorts.
with customer_outcomes as (
 select c.customer_id,c.channel,c.campaign,cast(date_trunc('month',c.signup_at) as date) as cohort_month,
 sum(case when e.event_at<c.signup_at+interval '30 days' then e.net_cash_cents else 0 end) as cash_30d_cents
 from {{ ref('stg_customers') }} c
 left join {{ ref('fct_invoices') }} i using(customer_id)
 left join {{ ref('fct_cash_events') }} e using(invoice_id)
 where c.signup_at+interval '30 days'<=timestamp '2026-11-30 23:59:59'
 group by 1,2,3,4
)
select cohort_month,channel,campaign,count(*) as customers,sum(cash_30d_cents) as cash_30d_cents,
 avg(cash_30d_cents) as cash_30d_per_customer_cents
from customer_outcomes group by 1,2,3
