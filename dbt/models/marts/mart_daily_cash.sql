select c.calendar_date as cash_date, coalesce(sum(e.net_cash_cents),0) as net_cash_cents
from {{ ref('stg_calendar') }} c
left join {{ ref('fct_cash_events') }} e on cast(e.event_at as date)=c.calendar_date
group by c.calendar_date
