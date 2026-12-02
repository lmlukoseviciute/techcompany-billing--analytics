with ranked as (
 select *, row_number() over (partition by subscription_id order by ingested_at desc) as row_rank
 from {{ source('raw', 'subscriptions') }}
)
select subscription_id, customer_id, product_id, started_at, cancelled_at, cancel_reason from ranked where row_rank = 1
