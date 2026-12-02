# Operational runbook

## Successful run

1. `python -m techcompany.pipeline` creates events and transactionally loads `app` + `raw`.
2. `dbt source freshness` checks extraction timestamps; `dbt build` builds models and enforces data tests.
3. `dbt docs generate` builds lineage/catalog metadata.
4. Python exports marts, analyzes experiments, runs forecast validation and scenario simulation.
5. `reports/runtime/run_manifest.json` changes from `running` to `success` only after all steps finish.
6. The dashboard reads runtime outputs only when the manifest says `success`; otherwise it falls back to the committed snapshot. File modification times invalidate cached CSVs.

A manifest also records seed, cutoff, target, row counts, elapsed time and summary metrics. The runner is synchronous and exits on error. Use the same command to retry after fixing the cause. Simultaneous runs against the same target are not supported.

## Failure handling

| Failure | Behavior | Action |
|---|---|---|
| Invalid operational rows / load failure | Transaction rolls back | Inspect exception; fix source data or schema |
| Missing password or unavailable PostgreSQL | Connection fails before transformations | Check exported variables and `docker compose ps` |
| Freshness failure | Downstream build blocked | Verify extraction completed; never bypass without explanation |
| dbt test failure | Runner stops before exporting fresh reports | Inspect `dbt/target/run_results.json`, failing query and upstream grain |
| Python analysis failure | No success manifest | Inspect inputs and traceback; don't publish incomplete outputs |
| Dashboard appears unchanged | It may be showing committed snapshot after failure | Inspect runtime manifest status and cutoff caption |

The `app` schema is a disposable synthetic source. The raw snapshot preserves repeated events within each run, not history across runs. Analytics tables are rebuilds, not an audit history. If production durability mattered, retain immutable batches and publish new warehouse versions atomically.

## Reproduction

Use Python 3.12, pinned direct dependencies in `pyproject.toml`, customers=8000, seed=42. Transitive versions from the verified environment are recorded in `requirements-lock.txt`; install them before `pip install --no-deps -e .` for closer reproduction. The lock targets the verified Python 3.12 Linux environment and may need platform-specific changes elsewhere.

Run twice and compare row counts and business summary fields, not ingestion timestamps or elapsed time. CI automates this. Smaller `--customers` values are useful for development but can leave experiments underpowered or missing an arm; those results are explicitly marked insufficient.

## PostgreSQL and BI

Docker Compose exposes PostgreSQL only on localhost. Use an analyst read-only account for BI in a real deployment; the local loader account owns project objects for simplicity. Do not reuse the example CI password outside the temporary CI service.

`docker compose stop` stops the server while retaining the named volume. `docker compose down` removes the service but retains the volume. Deleting the volume would delete the local synthetic database; it is unnecessary for normal reruns.

## Production extensions

Read replicas / event ingestion → immutable object storage → versioned raw tables → incremental dbt models with event-version tie-breakers → explicit backfills for late disputes → versioned publication of analytical marts → scheduled orchestration, alerting and ownership. Add secret management, least privilege and PII controls before handling any real data.
