with ranked as (
 select *, row_number() over (partition by refund_id order by ingested_at desc) as row_rank
 from {{ source('raw', 'refunds') }}
)
select refund_id, invoice_id, refunded_at, amount_cents from ranked where row_rank = 1
