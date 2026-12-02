# Metric dictionary

All money is stored in integer USD cents. Divide by 100 only for presentation. Unless specified, invoice metrics use due-date cohorts and include outcomes observed by 30 November 2026. A zero denominator is undefined, not evidence of a zero event rate; the dashboard uses zero for empty aggregate cards only and warns when the filtered dataset is empty.

| Metric | Numerator / value | Denominator / grain | Caveat |
|---|---|---|---|
| First-attempt success | Invoices whose attempt 1 succeeded | All issued invoices | Invoice rate, not attempts rate |
| Captured payments | Sum of successful attempt amounts | Invoice or capture-event grain | Before refunds, fees and dispute losses |
| 7-day retry recovery | Initially failed invoices paid within 7 days | Initially failed invoices with full 7-day follow-up | Excludes recent immature failures |
| Refund amount rate | Refunded cents | Captured cents in same invoice cohort | Amount rate; not fraction of customers |
| Observed dispute incidence | Disputed invoices | Paid invoices in same cohort | Immature recent cohorts; not network compliance metric |
| Open dispute exposure | Principal of currently open disputes | Invoice grain | Cash already debited in this simulation |
| Net collections | Captures minus refunds, lost dispute principal, processing fees and dispute fees | Invoice grain | Open disputed principal still included here |
| Net cash | Capture net of fees, minus refunds and dispute opening debits/fees, plus won principal | Actual event date | Net collections minus open exposure when aggregated over full history |
| Opening MRR | Monthly price of subscriptions active immediately before month start | Subscription snapshot | Not GAAP/IFRS revenue; no usage/proration |
| Opening-base churn | Opening active subscriptions cancelled during month | Subscriptions active before month start | Excludes newly acquired subscribers from both sides |
| Involuntary churn | Opening-base cancellations after unpaid invoice | Opening active subscriptions | Simulator's cause label, not inferred real causality |
| Support contact volume | Ticket count | Ticket opened date | Multiple tickets per customer possible |
| First response median | Median hours from open to first response | Responded tickets only | Unresponded tickets separately remain in backlog |
| 48-hour resolution | Mature tickets resolved within 48 h | All tickets with full 48 h follow-up | Includes unresolved tickets as failures |
| Resolution p90 | 90th percentile open-to-resolution hours | Resolved tickets only | Completion bias; do not compare alone |
| Backlog | Tickets without resolution at cutoff | Tickets in selected opening-date cohort | Not historical daily backlog |
| CSAT | Mean 1–5 score | Respondents only | Report response coverage and nonresponse bias |
| Acquisition cash/customer | Cash events in first 30 days after signup | Customers with complete 30-day follow-up | No marketing spend; not ROAS, CAC, or lifetime value |
| Experiment lift | Treatment outcome rate minus control rate | Mature randomized customers, ITT | Percentage points, not percent relative lift |
| Forecast MAE | Mean absolute daily forecast error | 28 holdout days | USD/day |
| Forecast WAPE | Sum absolute daily errors | Sum absolute actual daily cash | Handles signed actuals; no percentage error per near-zero day |

## Cash reconciliation example

A $19.99 successful payment with an $0.88 processing fee contributes $19.11 cash. If a dispute opens later, $19.99 principal and $15 fee leave cash on that later date. A won dispute returns $19.99; the $15 fee remains paid. An open dispute's principal remains exposure, not a confirmed final loss.

The `cash_reconciliation` dbt test verifies total cash equals invoice net collections minus open dispute exposure. Refunds and disputes are mutually exclusive per invoice in the generator to avoid unsupported double-recovery cases. Real systems need partial disputes, overlapping adjustments, reconciliation IDs and processor balance transactions.
