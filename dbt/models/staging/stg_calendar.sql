with ranked as (
 select *, row_number() over (partition by calendar_date order by ingested_at desc) as row_rank
 from {{ source('raw', 'calendar') }}
)
select calendar_date from ranked where row_rank = 1
