-- Opening active base. New subscriptions this month excluded from churn numerator.
with months as (select calendar_date as month_start from {{ ref('stg_calendar') }} where extract(day from calendar_date)=1)
select m.month_start,p.product_id,
 sum(case when s.started_at<m.month_start and (s.cancelled_at is null or s.cancelled_at>=m.month_start) then 1 else 0 end) as opening_active,
 sum(case when s.started_at<m.month_start and (s.cancelled_at is null or s.cancelled_at>=m.month_start) then p.monthly_price_cents else 0 end) as opening_mrr_cents,
 sum(case when s.started_at<m.month_start and s.cancelled_at>=m.month_start and s.cancelled_at<m.month_start+interval '1 month' then 1 else 0 end) as opening_base_cancellations,
 sum(case when s.started_at<m.month_start and s.cancelled_at>=m.month_start and s.cancelled_at<m.month_start+interval '1 month' and s.cancel_reason='involuntary' then 1 else 0 end) as involuntary_cancellations
from months m cross join {{ ref('stg_products') }} p
left join {{ ref('stg_subscriptions') }} s on s.product_id=p.product_id
group by 1,2
