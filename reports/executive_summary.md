# Executive report · TechCompany

**Synthetic demonstration, seed 42. Observation window: 1 January–30 November 2026.** No result describes a real company or supports a real deployment decision.

## The decision

Both simulated strategies improve their primary outcome in this dataset, but **hold both strategies**: neither reaches the planned sample size in each arm, and neither rules out more than the allowed 2 percentage points of guardrail harm. Positive primary results alone are insufficient.

## Business overview

| Metric | Simulated result |
|---|---:|
| Customers | 8,000 |
| Invoices | 36,017 |
| Payment attempts | 43,344 |
| Support tickets | 4,898 |
| Captured payments | $678,816.75 |
| Net cash after observed adjustments and fees | $602,106.51 |
| First-attempt payment success | 86.72% |
| Observed disputes | 504 |
| Open disputed principal | $1,059.48 |

Captures and cash are not accounting revenue or profit. The cash gap includes refunds, fees and dispute debits. Open disputes could resolve later, and recent cohorts have had less time to accumulate risk events.

## Experiment readout

| Study | Mature control / treatment | Primary lift | 97.5% interval | Guardrail upper 95% bound | Required per arm |
|---|---:|---:|---|---:|---:|
| smart_retry | 1,386 / 1,465 | +10.07 pp | +5.90 to +14.18 pp | +2.12 pp | 1,895 |
| guided_support | 799 / 769 | +14.26 pp | +8.91 to +19.48 pp | +5.90 pp | 1,781 |

The smart-retry guardrail is refund/dispute incidence within 30 days per assigned customer. Guided support uses reopening within seven days of assignment per assigned customer. SRM checks do not flag either allocation. Recent assignments are explicitly excluded from outcome analysis until the shared 30-day observation requirement is met.

Next step: investigate why guided support's faster resolution also coincides with more observed early reopenings under the chosen definition. In a real study, improve quality controls and prospectively extend follow-up/sample size according to a new protocol; do not keep sampling until a desired p-value appears.

## Observational channel analysis

| Channel | Invoices | First-attempt success |
|---|---:|---:|
| affiliate | 5,058 | 80.68% |
| organic | 11,178 | 87.91% |
| paid_search | 8,940 | 88.81% |
| paid_social | 10,841 | 86.58% |

These are descriptive associations. The generator explicitly embeds channel risk differences, and acquisition composition can confound comparisons. This chart is not evidence that a marketing channel causes payment failures. A real team would compare product/country/cohort mix and test clearer acquisition messaging with randomized assignment.

## Forecast and scenario planning

The development folds select `trailing_mean`. On the untouched 28-day holdout, daily MAE is **$352.45** and WAPE is **14.47%**. The next-30-day baseline is **$73,059.19**. This assumes recent cash behavior continues.

Residual bands are descriptive, not calibrated prediction intervals. Scenario percentiles capture random variation under chosen assumptions, not confidence in a treatment effect.

| Assumed recovery lift | Mean incremental net cash | Simulated 5th–95th percentile |
|---|---:|---:|
| 0 pp | $-10.88 | $-10.88 to $-10.88 |
| 3 pp | $271.75 | $160.70 to $393.59 |
| 6 pp | $557.99 | $395.20 to $737.63 |

The zero-lift scenario still incurs the assumed per-eligible-invoice intervention cost. Scenario inputs are documented in the dashboard and source code.

## Recommendations by stakeholder

| Team | Proposed next action | Evidence needed |
|---|---|---|
| Billing | Validate retry effects with eligibility by decline type and sufficient follow-up | Recovery lift, net cash, guardrail safety |
| Support | Review reopening drivers before scaling guided handling | Root-cause review, quality outcomes, repeat-contact window |
| Finance | Reconcile processor balances and model late dispute outcomes | Settlement ledger, open exposures, forecast backtests |
| Product / Marketing | Investigate cohort mix and billing-message clarity | Adjusted descriptive analysis, then a randomized messaging trial |
| Data | Add immutable ingestion and late-event backfill before production scale | Replay/idempotence evidence, freshness and reconciliation monitoring |

This report illustrates how to communicate uncertainty and decisions. It is not a claim of actual financial improvements achieved.
