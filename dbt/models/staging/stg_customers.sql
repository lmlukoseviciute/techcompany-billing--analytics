with ranked as (
 select *, row_number() over (partition by customer_id order by ingested_at desc) as row_rank
 from {{ source('raw', 'customers') }}
)
select customer_id, signup_at, country, channel, campaign from ranked where row_rank = 1
