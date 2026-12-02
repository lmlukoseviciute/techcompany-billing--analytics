with ranked as (
 select *, row_number() over (partition by invoice_id order by ingested_at desc) as row_rank
 from {{ source('raw', 'invoices') }}
)
select invoice_id, subscription_id, due_at, amount_cents, currency from ranked where row_rank = 1
