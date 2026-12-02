-- Signed cash events on their actual dates. Dispute debit at opening, return if won.
with events as (
 select 'payment' as event_type, attempt_id as source_id, invoice_id, attempted_at as event_at,
 amount_cents-fee_cents as net_cash_cents
 from {{ ref('stg_payment_attempts') }} where status='succeeded'
 union all
 select 'refund',refund_id,invoice_id,refunded_at,-amount_cents from {{ ref('stg_refunds') }}
 union all
 select 'dispute_open',dispute_id,invoice_id,opened_at,-amount_cents-fee_cents from {{ ref('stg_disputes') }}
 union all
 select 'dispute_won',dispute_id,invoice_id,resolved_at,amount_cents from {{ ref('stg_disputes') }} where status='won'
)
select e.*,i.product_id,i.country,i.channel from events e join {{ ref('fct_invoices') }} i using (invoice_id)
