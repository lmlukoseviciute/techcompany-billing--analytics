with ranked as (
 select *, row_number() over (partition by attempt_id order by ingested_at desc) as row_rank
 from {{ source('raw', 'payment_attempts') }}
)
select attempt_id, invoice_id, attempted_at, attempt_number, status, decline_code, amount_cents, fee_cents from ranked where row_rank = 1
