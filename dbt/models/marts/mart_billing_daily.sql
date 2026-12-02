select cast(due_at as date) as invoice_date,product_id,country,channel,
 count(*) as invoices,sum(amount_cents) as billed_cents,sum(captured_cents) as captured_cents,
 sum(first_attempt_success) as first_attempt_successes,
 sum(case when first_attempt_success=0 and retry_window_mature=1 then 1 else 0 end) as mature_failed_invoices,
 sum(case when retry_window_mature=1 then recovered_7d else 0 end) as recovered_invoices_7d,
 sum(refund_cents) as refund_cents,sum(dispute_count) as disputes,
 sum(lost_dispute_cents) as lost_dispute_cents,sum(open_dispute_exposure_cents) as open_dispute_exposure_cents,
 sum(net_collections_cents) as net_collections_cents
from {{ ref('fct_invoices') }} group by 1,2,3,4
