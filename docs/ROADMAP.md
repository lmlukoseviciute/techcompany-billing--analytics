# Delivery plan and learning roadmap

| Phase | Deliverable | Status | Definition of done |
|---|---|---|---|
| 1: Frame the problem | Business questions, KPIs, fictitious schema | Implemented | Grains, denominators and money semantics documented |
| 2: Build source and pipeline | Python events, operational DB, raw extraction | Implemented | Seeded history, relational constraints, repeatable load |
| 3: Model trusted data | dbt staging, facts and marts | Implemented | Deduplication, tests, lineage and cash reconciliation |
| 4: Explore and communicate | Dashboard and executive report | Implemented | Filterable views, caveats, suggested next decisions |
| 5: Evaluate interventions | Two simulated A/B studies | Implemented | ITT, power, SRM, effect intervals, guardrails and hold decisions |
| 6: Plan financially | Baseline forecast and Monte Carlo scenarios | Implemented | Chronological evaluation, explicit assumptions and errors |
| 7: Extend experiments | Renewal transparency and self-service studies | Designed, not implemented | Protocol, new events and sufficient follow-up |
| 8: Add warehouse BI | Power BI or Tableau workbook | Guide only | Published workbook using tested marts |
| 9: Scale ingestion | Incremental events, late changes, orchestration | Future work | Replay-safe merges, backfills, monitoring and atomic publishing |
| 10: Cloud warehouse | BigQuery or ClickHouse adaptation | Future work | Tested adapter-specific SQL and cost/performance evidence |

## Suggested learning sequence

1. Run the default project and explore all dashboard tabs.
2. Trace one invoice from `app.invoices` through payment attempts to `analytics.fct_invoices`.
3. Explain why joining raw retries and refunds can multiply money, and why pre-aggregation prevents it.
4. Modify a synthetic assumption, rerun with the same seed, and compare the resulting cohort analysis.
5. Read the experiment protocol before changing a metric; explain why a small p-value does not clear a guardrail.
6. Add one metric with a written definition and a dbt test that would catch a real error.
7. Build a Power BI page using ratio-of-sums measures and compare it with the dashboard.
8. Add a third experiment only after defining eligibility, allocation, follow-up, sample size and decision rules.

## Interview walkthrough (about five minutes)

Explain the question → show the architecture → point to one invoice-grain SQL model → demonstrate a money reconciliation test → show an experiment HOLD despite a positive primary metric → explain one trade-off and the next step. Describe synthetic results as demonstrations, never as business achievements.
