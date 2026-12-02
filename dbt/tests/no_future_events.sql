select invoice_id from {{ ref('fct_cash_events') }} where event_at>timestamp '2026-11-30 23:59:59'
union all
select invoice_id from {{ ref('fct_invoices') }} where due_at>timestamp '2026-11-30 23:59:59'
