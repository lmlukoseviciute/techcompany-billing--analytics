with ranked as (
 select *, row_number() over (partition by ticket_id order by ingested_at desc) as row_rank
 from {{ source('raw', 'support_tickets') }}
)
select ticket_id, customer_id, invoice_id, opened_at, first_response_at, resolved_at, reopened_at, category, csat from ranked where row_rank = 1
