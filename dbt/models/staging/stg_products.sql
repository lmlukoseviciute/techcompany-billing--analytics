with ranked as (
 select *, row_number() over (partition by product_id order by ingested_at desc) as row_rank
 from {{ source('raw', 'products') }}
)
select product_id, product_name, vertical, monthly_price_cents from ranked where row_rank = 1
