# BI handoff: Streamlit now, warehouse BI later

## Implemented dashboard

`streamlit run dashboard/app.py` renders five tabs from tested CSV exports. A checked-in snapshot lets reviewers inspect it without generating a database first. Runtime outputs from either database backend replace the snapshot when a successful run exists.

## Power BI / Tableau connection

1. Run PostgreSQL using the README commands and complete `python -m techcompany.pipeline --target postgres`.
2. In your BI tool choose the PostgreSQL connector. Server: localhost:5432; database: techcompany. Use your configured credentials.
3. Select only tables in `analytics`. Prefer marts at their documented grains instead of joining raw tables in the BI layer.
4. Use Import mode for this small local demo. Keep account credentials out of the report repository.
5. Build product/channel/date slicers for billing and support. Do not apply those slicers to prespecified experiment estimates without a separate exploratory label.
6. Refresh only after a successful pipeline run. No BI workbook is included yet.

## Suggested pages

| Page | Tables | Visuals |
|---|---|---|
| Billing overview | mart_billing_daily | Captures, first-attempt success, recovery, cohort trend |
| Risk | fct_invoices, fct_cash_events | Refund amounts, disputes, open exposure, signed cash |
| Support | fct_support | Ticket volume, 48 h resolution, backlog, response and resolution distributions |
| Retention | mart_subscription_monthly | Opening MRR, opening-base churn, involuntary cancellations |
| Acquisition | mart_acquisition_cohorts | 30-day cash per customer by cohort and channel |
| Experiments | exported experiment_results.csv | Arm counts, absolute lift, intervals, guardrail status |

## Example Power BI measures

```dax
First Attempt Success % =
DIVIDE(SUM(mart_billing_daily[first_attempt_successes]), SUM(mart_billing_daily[invoices]))

Retry Recovery % =
DIVIDE(SUM(mart_billing_daily[recovered_invoices_7d]), SUM(mart_billing_daily[mature_failed_invoices]))

Captured USD = DIVIDE(SUM(mart_billing_daily[captured_cents]), 100)
```

These are ratio-of-sums measures. Averaging already-aggregated row percentages would overweight small cohorts. Keep invoice date, payment date and ticket date separate in the semantic model; they answer different questions.
