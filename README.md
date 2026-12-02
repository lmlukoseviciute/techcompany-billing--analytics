# TechCompany · Subscription Billing & Support Analytics

[![Validate analytics](https://github.com/lmlukoseviciute/techcompany-billing--analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/lmlukoseviciute/techcompany-billing--analytics/actions/workflows/ci.yml)

**A reproducible analyst portfolio: turn subscription events into trusted billing KPIs, evaluate two randomized strategies, and quantify cash-flow scenarios.**

TechCompany is a fictional consumer technology business with health, education and entertainment subscriptions. Every customer, payment and result in this repository is invented. The schema is a plausible educational design, not a reconstruction of any real company's systems. This is a working analytics demonstration, not production payment software.

![Synthetic business overview](reports/overview.png)

## Start here

- **Business findings:** [executive report](reports/executive_summary.md).
- **Complete architecture and table grains:** [data model](docs/DATA_MODEL.md).
- **Exact KPI definitions:** [metric dictionary](docs/METRICS.md).
- **Experiment hypotheses and decision rules:** [experiment protocol](docs/EXPERIMENTS.md).
- **How to operate and extend the workflow:** [runbook](docs/RUNBOOK.md).
- **Power BI / Tableau connection plan:** [BI guide](docs/BI_GUIDE.md).
- **What is built versus planned:** [roadmap](docs/ROADMAP.md).

## The business questions

1. Where do payments fail, and how much is recovered within seven days?
2. How do refunds, disputes and processor fees affect net cash?
3. Which products and acquisition cohorts generate support demand and weaker collections?
4. Does a smarter retry strategy improve recovery without increasing refunds or disputes?
5. Does guided support improve resolution without increasing reopened tickets?
6. What cash could we expect next month, and how sensitive is it to recovery assumptions?

## What this demonstrates

| Skill | Evidence in this repository |
|---|---|
| Python engineering | Seeded event generator, database adapters, fail-fast batch runner, structured run manifests |
| SQL | Foreign keys and checks; window-function deduplication; conditional aggregation; cohort analysis; reconciled event ledger |
| dbt | 10 sources, 10 staging views, 8 analytical tables, lineage, freshness checks and 53 data tests |
| Data quality | Primary/foreign keys, duplicate removal, temporal validity, monetary conservation and cash reconciliation |
| Billing analysis | First-attempt success, retries, refunds, disputes, opening-base churn and support SLAs |
| Experimentation | Customer randomization, intent-to-treat, mature windows, power calculation, SRM, confidence intervals and guardrails |
| Forecasting | Rolling development folds, untouched holdout, transparent forecast baselines and error reporting |
| Scenario modeling | Monte Carlo what-if analysis with explicit cost/risk assumptions |
| BI | Five-tab interactive Streamlit dashboard, filters, exports and warehouse connection instructions |
| Delivery | PostgreSQL + DuckDB targets, Docker Compose, GitHub Actions and documented trade-offs |

## Run the project

Use **Python 3.12** for the tested environment. Run all commands from this repository's root. The project is meant to be cloned and installed in editable mode.

```bash
git clone https://github.com/lmlukoseviciute/techcompany-billing--analytics.git
cd techcompany-billing--analytics
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Or macOS/Linux:

```bash
source .venv/bin/activate
```

Then:

```bash
python -m pip install -e ".[dev]"
python -m techcompany.pipeline
python -m pytest -q
streamlit run dashboard/app.py
```

The default DuckDB path needs no server, accounts or API keys. The first run creates `data/techcompany.duckdb`, builds and tests the warehouse, produces analysis CSVs under `reports/runtime/`, and generates dbt documentation. The dashboard can also show the checked-in `reports/snapshot/` results before you rerun the pipeline.

To inspect the SQL database:

```bash
python -c "import duckdb; c=duckdb.connect('data/techcompany.duckdb'); print(c.sql('select * from analytics.mart_billing_daily limit 10'))"
```

### PostgreSQL route

PostgreSQL demonstrates a server-based relational warehouse. DuckDB runs the same model logic locally. Only the connection and loading adapters differ.

Set a local demo password in the shell. Do not commit credentials.

```powershell
# PowerShell
$env:PGPASSWORD = "choose-a-local-demo-password"
docker compose up -d --wait
python -m techcompany.pipeline --target postgres
streamlit run dashboard/app.py
```

```bash
# macOS/Linux
export PGPASSWORD='choose-a-local-demo-password'
docker compose up -d --wait
python -m techcompany.pipeline --target postgres
streamlit run dashboard/app.py
```

Optional environment variables: `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, `PGPASSWORD`. Defaults: localhost, 5432, techcompany, analyst; password is required for PostgreSQL. `.env` is not automatically loaded by Python; set variables in your shell. Compose may read `.env`, but the Python runner still needs the same values exported.

**Use a dedicated demo database.** Each pipeline run transactionally replaces the project's `app` tables and `raw` snapshots, then rebuilds its `analytics` models. It is not designed to connect to a real billing system.

## How data flows, step by step

```mermaid
flowchart TD
  A["Python: seeded business events"] --> B["app: operational SQL tables"]
  B --> C["raw: extracted snapshots and load timestamps"]
  C --> D["dbt staging: one row per source key"]
  D --> E["dbt marts: reconciled facts and metrics"]
  E --> F["Python: experiments and forecasting"]
  E --> G["BI-ready tables and CSV exports"]
  F --> H["Dashboard and decision report"]
  G --> H
```

### 1. Invent a coherent operational history

`src/techcompany/generate.py` creates **8,000 customers** by default, using random seed **42**, over **1 January–30 November 2026**. Each customer has one subscription to MoveWell, LearnLoop or PlayNest. All prices are USD; amounts are integer cents.

The generator creates monthly invoices from signup until cancellation or the observation cutoff. Each invoice has an initial payment attempt, and failed invoices can have retries on day three and day six. A successful charge can later be refunded or disputed. Disputes can remain open at the cutoff. Tickets can remain unresolved, and only some resolved tickets have CSAT responses.

Synthetic acquisition differences are deliberately embedded, including higher decline probability for affiliate customers and a change in paid-social acquisition after July. These are assumptions in a simulator, not discovered facts about real customers.

### 2. Load an operational SQL database

`sql/operational_schema.sql` defines 10 tables with primary keys, foreign keys and selected checks. Python loads the generated rows into the `app` schema. These tables imitate how a subscription application could store state and events.

The operational and analytical layers share one database in this compact demo, but have separate schemas and responsibilities. A real implementation would read from a replica or event stream rather than rebuild application tables.

### 3. Extract a raw snapshot

`storage.py` copies `app` tables into `raw`, adding `ingested_at`. A small payment-event subset is deliberately replayed to simulate duplicate webhook delivery. Raw tables preserve those repeats; staging removes them.

This is a **full-snapshot batch ELT** pipeline. It is not CDC or a claim of incremental processing. Repeating a run with the same seed produces the same business rows and analytical totals; ingestion timestamps and runtime durations naturally change.

Freshness checks measure the time since extraction, not the age of the historical event itself. A fresh extraction of data ending in November is still a historical simulation.

### 4. Standardize and deduplicate with dbt

Each `stg_*` model uses `row_number()` over a source key ordered by ingestion time. The current generator produces exact replay duplicates; it does not simulate conflicting equal-timestamp revisions. A real source needs an event version or sequence tie-breaker and deletion handling.

Staging preserves one row per natural source key. dbt references expose lineage, so changing a source or model has visible downstream dependencies.

### 5. Build analytical facts and marts

The most important table is `fct_invoices`: one row per invoice with attempts, captured amounts, refunds, dispute losses and exposure. Payment, refund and dispute child tables are aggregated **before** joining. Otherwise, a join between three retries and two refunds could duplicate amounts.

`fct_cash_events` instead records signed movements on the actual payment, refund and dispute dates. A dispute debit occurs when the case opens; a won dispute returns principal later. Fees remain paid. This prevents a delayed refund from being incorrectly treated as cash leaving on the invoice date.

The downstream marts answer daily billing, daily cash, monthly retention and acquisition-cohort questions. `fct_support` keeps ticket grain. `fct_experiment_outcomes` keeps randomized-customer grain. Their different grains are intentional.

### 6. Analyze strategy changes

Python reads tested dbt output, not raw event joins. Two simulated experiments are included:

- **Smart retry:** treatment changes recovery probability for the first eligible failed invoice; the primary outcome is recovery within seven days.
- **Guided support:** treatment changes resolution time for the first eligible ticket; the primary outcome is resolution within 48 hours.

Assignment is deterministic 50/50 hashing at customer level. Customers enter at most one experiment, preventing overlapping interventions. Analysis includes assigned customers regardless of success. All outcome analysis requires 30 days of follow-up; incomplete late assignments are reported separately.

The analysis reports control/treatment rates, percentage-point differences, confidence intervals, Fisher exact p-values, Holm-adjusted p-values, sample-ratio checks and prospective sample-size requirements. Guardrail uncertainty can block a positive primary result. See the [complete protocol](docs/EXPERIMENTS.md).

### 7. Forecast and model scenarios

Two deliberately transparent cash baselines compete: the last 28-day average and weekday averages from the last 28 days. Three chronological development folds select the model. The final 28 days are held out for error evaluation. Only after evaluation is the selected baseline refit for a 30-day projection.

Forecast bands are descriptive holdout-residual bands, not calibrated prediction intervals. Scenario analysis separately asks what happens under assumed 0, 3 or 6 percentage-point recovery improvements, with explicit fees, refund risk and dispute risk. Those assumptions are not estimated causal effects.

### 8. Present the decision

The Streamlit dashboard contains five views: Billing & Risk; Support; Retention & Acquisition; Experiments; Forecast & Scenarios. Product, channel and date filters affect Billing and Support. Trial and forecasting tabs intentionally retain their full analysis populations.

The dashboard consumes CSV exports from a successful pipeline run. It does not execute ad hoc queries against an application database. Power BI or Tableau can instead query the PostgreSQL `analytics` schema directly; see the [BI guide](docs/BI_GUIDE.md).

## Repository map

```text
src/techcompany/       Python generator, adapters, runner, statistics and forecasts
sql/                   Operational database DDL and example analyst queries
dbt/models/staging/    Deduplicated source views
dbt/models/marts/      Invoice, cash, support, retention, cohort and experiment models
dbt/tests/             Financial, temporal and assignment checks
dashboard/             Interactive Streamlit app
reports/snapshot/      Reproducible, synthetic example outputs
reports/               Executive findings and overview figure
docs/                  Architecture, definitions, experiment protocol and runbook
tests/                 Python and dashboard regression checks
.github/workflows/     DuckDB and PostgreSQL CI jobs
compose.yml            Local PostgreSQL service
```

## Verification

```bash
python -m pytest -q
cd dbt
dbt source freshness --profiles-dir .
dbt build --profiles-dir .
dbt docs generate --profiles-dir .
dbt docs serve --profiles-dir .
```

Use `--target postgres` for standalone dbt commands against PostgreSQL. The pipeline already performs freshness, build/tests and docs generation in that order. CI runs both database targets, repeats the pipeline to check reproducibility, runs Python/dashboard tests and uploads evidence. See [validation notes](docs/VALIDATION.md) and the [Actions page](https://github.com/lmlukoseviciute/techcompany-billing--analytics/actions).

## Scope and limitations

- Synthetic results demonstrate analytical methods; they cannot establish real commercial impact or real-world treatment effects.
- USD only; monthly plans only; one subscription per customer; no trials, upgrades, tax, FX, annual contracts or deferred-revenue ledger. Net cash is not accounting revenue or profit.
- Snapshot state is evaluated at a fixed cutoff. Late disputes cause right censoring; observed dispute incidence is not a card-network monitoring ratio.
- Raw loads are transactionally replaced, but a complete dbt run is not one atomic warehouse transaction. A failed build blocks publishing the CSV results; database BI consumers need a production release strategy.
- Small, in-memory batches and full rebuilds are intentional. CDC, durable orchestration, incremental merge, historical backfills, alert routing and production access controls are future work.
- The BI implementation is Streamlit. The repository includes a Power BI/Tableau connection guide, not a completed `.pbix` or Tableau workbook. It does not claim cloud warehouse deployment.
- Forecasts use a short synthetic history without annual seasonality, holidays, external drivers or calibrated uncertainty. They are benchmarks for a richer future model.

## References

Implementation references: [dbt data tests](https://docs.getdbt.com/docs/build/data-tests), [dbt PostgreSQL setup](https://docs.getdbt.com/docs/local/connect-data-platform/postgres-setup), [dbt DuckDB setup](https://docs.getdbt.com/docs/local/connect-data-platform/duckdb-setup), [statsmodels two-proportion intervals](https://www.statsmodels.org/stable/generated/statsmodels.stats.proportion.confint_proportions_2indep.html), [statsmodels power](https://www.statsmodels.org/stable/generated/statsmodels.stats.power.NormalIndPower.solve_power.html), [Streamlit documentation](https://docs.streamlit.io/get-started/tutorials/create-an-app).
