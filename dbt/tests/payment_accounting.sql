select invoice_id from {{ ref('fct_invoices') }}
where captured_cents not in (0,amount_cents) or refund_cents>captured_cents
 or refund_cents+lost_dispute_cents+open_dispute_exposure_cents>captured_cents
 or (paid_at is not null and paid_at<due_at)
