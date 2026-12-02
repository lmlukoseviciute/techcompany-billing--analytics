# Validation evidence

## Verified locally

- Default run: Python 3.12; seed 42; 8,000 customers.
- DuckDB end-to-end generation → load → source freshness → dbt build/tests → docs → analyses and exports.
- 10 source freshness checks pass.
- 18 dbt models build, and all 53 dbt data tests pass.
- Repeated full run reproduces row counts and business summary totals.
- Six pytest checks cover generator determinism, source event invariants, known statistical effect/zero-event boundaries, missing arms/immature exclusions, forecast holdout isolation, and dashboard/default-plus-empty-filter behavior.
- Dependency consistency checked with `pip check`.

## PostgreSQL verification

A complete PostgreSQL 16 job is provided in GitHub Actions, including two pipeline runs and Python/dashboard tests. The local execution environment cannot open server sockets, so local PostgreSQL integration could not run. Consult the current [Actions result](https://github.com/lmlukoseviciute/techcompany-billing--analytics/actions) for remote verification status; a configured job is not itself proof of a passing run.

## Scope

These checks validate this synthetic demonstration and specific invariants. They do not prove production robustness, financial compliance, or that real-world interventions work. The overview figure is a generated chart of snapshot data, not a screenshot of the interactive app.
