-- One randomized customer per experiment; assignment precedes every outcome.
select a.*,
 case when a.assigned_at+interval '30 days'<=timestamp '2026-11-30 23:59:59' then 1 else 0 end as mature_30d,
 case when a.experiment_id='smart_retry' then
   case when i.paid_at>=a.assigned_at and i.paid_at<=a.assigned_at+interval '7 days' then 1 else 0 end
 else case when t.resolved_at>=a.assigned_at and t.resolved_at<=a.assigned_at+interval '48 hours' then 1 else 0 end end as primary_success,
 case when a.experiment_id='smart_retry' then
   case when exists(select 1 from {{ ref('stg_refunds') }} r where r.invoice_id=a.invoice_id and r.refunded_at between a.assigned_at and a.assigned_at+interval '30 days')
     or exists(select 1 from {{ ref('stg_disputes') }} d where d.invoice_id=a.invoice_id and d.opened_at between a.assigned_at and a.assigned_at+interval '30 days') then 1 else 0 end
 else case when t.reopened_at between a.assigned_at and a.assigned_at+interval '7 days' then 1 else 0 end end as guardrail_event
from {{ ref('stg_experiment_assignments') }} a
join {{ ref('fct_invoices') }} i using(invoice_id)
left join {{ ref('stg_support_tickets') }} t on t.ticket_id=a.ticket_id
