select a.assignment_id from {{ ref('fct_experiment_outcomes') }} a
join {{ ref('fct_invoices') }} i using(invoice_id)
left join {{ ref('stg_support_tickets') }} t on a.ticket_id=t.ticket_id
where a.customer_id<>i.customer_id
 or (a.experiment_id='smart_retry' and (i.first_attempt_success<>0 or a.assigned_at<>i.due_at))
 or (a.experiment_id='guided_support' and (t.ticket_id is null or t.customer_id<>a.customer_id or t.opened_at<>a.assigned_at))
union all
select min(assignment_id) from {{ ref('fct_experiment_outcomes') }} group by customer_id having count(*)>1
