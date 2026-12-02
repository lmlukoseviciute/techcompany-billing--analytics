select t.*,i.product_id,i.country,i.channel,
 {{ hours_between('t.opened_at','t.first_response_at') }} as first_response_hours,
 {{ hours_between('t.opened_at','t.resolved_at') }} as resolution_hours,
 case when t.opened_at+interval '48 hours' <= timestamp '2026-11-30 23:59:59' then 1 else 0 end as mature_48h,
 case when t.resolved_at<=t.opened_at+interval '48 hours' then 1 else 0 end as resolved_48h,
 case when t.resolved_at is null then 1 else 0 end as is_backlog
from {{ ref('stg_support_tickets') }} t join {{ ref('fct_invoices') }} i using (invoice_id)
