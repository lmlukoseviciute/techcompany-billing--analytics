with ranked as (
 select *, row_number() over (partition by dispute_id order by ingested_at desc) as row_rank
 from {{ source('raw', 'disputes') }}
)
select dispute_id, invoice_id, opened_at, resolved_at, status, amount_cents, fee_cents from ranked where row_rank = 1
