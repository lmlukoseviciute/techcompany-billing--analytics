-- Which acquisition channels have weaker first-attempt payment success?
SELECT channel, COUNT(*) AS invoices,
       1.0 * SUM(first_attempt_success) / NULLIF(COUNT(*),0) AS first_attempt_success_rate,
       SUM(captured_cents)/100.0 AS captured_usd,
       SUM(refund_cents)/100.0 AS refunded_usd
FROM analytics.fct_invoices
GROUP BY channel ORDER BY first_attempt_success_rate;

-- Observed dispute incidence: use mature 60-day invoice cohorts to reduce censoring.
-- This is not a card-network monitoring ratio, and a 60-day window is not exhaustive.
SELECT product_id, COUNT(*) AS paid_invoices,
       1.0*SUM(dispute_count)/NULLIF(COUNT(*),0) AS observed_dispute_incidence
FROM analytics.fct_invoices
WHERE paid_at IS NOT NULL AND due_at + INTERVAL '60 days' <= TIMESTAMP '2026-11-30 23:59:59'
GROUP BY product_id;

-- Correct ticket SLA denominator: include unresolved but fully observed tickets.
SELECT category, COUNT(*) AS mature_tickets,
       1.0*SUM(resolved_48h)/NULLIF(COUNT(*),0) AS resolved_48h_rate
FROM analytics.fct_support WHERE mature_48h=1 GROUP BY category;

-- Reconcile an invoice cohort to cash over the whole observation period.
SELECT SUM(net_collections_cents-open_dispute_exposure_cents)/100.0 AS net_cash_usd
FROM analytics.fct_invoices;
