with ranked as (
 select *, row_number() over (partition by assignment_id order by ingested_at desc) as row_rank
 from {{ source('raw', 'experiment_assignments') }}
)
select assignment_id, experiment_id, customer_id, invoice_id, ticket_id, assigned_at, variant from ranked where row_rank = 1
