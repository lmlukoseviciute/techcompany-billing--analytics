-- Grain: one invoice. Aggregate child tables BEFORE joining: no monetary fanout.
with payments as (
 select invoice_id, count(*) as attempts,
 max(case when attempt_number=1 and status='succeeded' then 1 else 0 end) as first_attempt_success,
 min(case when status='succeeded' then attempted_at end) as paid_at,
 sum(case when status='succeeded' then amount_cents else 0 end) as captured_cents,
 sum(fee_cents) as processing_fee_cents
 from {{ ref('stg_payment_attempts') }} group by invoice_id
), refunds as (
 select invoice_id, sum(amount_cents) as refund_cents from {{ ref('stg_refunds') }} group by invoice_id
), disputes as (
 select invoice_id, count(*) as dispute_count,
 sum(case when status='lost' then amount_cents else 0 end) as lost_dispute_cents,
 sum(case when status='open' then amount_cents else 0 end) as open_dispute_exposure_cents,
 sum(fee_cents) as dispute_fee_cents from {{ ref('stg_disputes') }} group by invoice_id
)
select i.*, s.customer_id,s.product_id,c.country,c.channel,c.campaign,
 p.attempts,p.first_attempt_success,p.paid_at,p.captured_cents,p.processing_fee_cents,
 coalesce(r.refund_cents,0) as refund_cents,coalesce(d.dispute_count,0) as dispute_count,
 coalesce(d.lost_dispute_cents,0) as lost_dispute_cents,
 coalesce(d.open_dispute_exposure_cents,0) as open_dispute_exposure_cents,
 coalesce(d.dispute_fee_cents,0) as dispute_fee_cents,
 p.captured_cents - coalesce(r.refund_cents,0) - coalesce(d.lost_dispute_cents,0)
 - p.processing_fee_cents - coalesce(d.dispute_fee_cents,0) as net_collections_cents,
 case when i.due_at + interval '7 days' <= timestamp '2026-11-30 23:59:59' then 1 else 0 end as retry_window_mature,
 case when p.first_attempt_success=0 and p.paid_at<=i.due_at + interval '7 days' then 1 else 0 end as recovered_7d
from {{ ref('stg_invoices') }} i
join {{ ref('stg_subscriptions') }} s using (subscription_id)
join {{ ref('stg_customers') }} c using (customer_id)
join payments p using (invoice_id)
left join refunds r using (invoice_id)
left join disputes d using (invoice_id)
