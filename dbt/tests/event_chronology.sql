select ticket_id from {{ ref('fct_support') }} where first_response_at<opened_at or resolved_at<first_response_at or reopened_at<resolved_at
union all
select dispute_id from {{ ref('stg_disputes') }} where resolved_at<opened_at
