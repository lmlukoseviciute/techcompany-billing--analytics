"""Small adapter boundary. Only trusted, internal table identifiers enter SQL."""
import os
import re
from pathlib import Path
import pandas as pd
from .schema import TABLES, ddl
ROOT = Path(__file__).resolve().parents[2]
def columns(table):
    # Split the DDL only at top-level commas (CHECK/UNIQUE can contain commas).
    parts=re.split(r",(?![^()]*\))",TABLES[table])
    return [p.strip().split()[0] for p in parts if not p.strip().startswith('UNIQUE')]
def connect(target='duckdb'):
    if target=='postgres':
        import psycopg
        return psycopg.connect(host=os.getenv('PGHOST','localhost'),port=os.getenv('PGPORT','5432'),dbname=os.getenv('PGDATABASE','techcompany'),user=os.getenv('PGUSER','analyst'),password=os.environ['PGPASSWORD'])
    import duckdb
    (ROOT/'data').mkdir(exist_ok=True)
    return duckdb.connect(str(ROOT/'data/techcompany.duckdb'))
def frame(conn,sql,target):
    if target=='duckdb': return conn.execute(sql).fetchdf()
    cur=conn.execute(sql)
    return pd.DataFrame(cur.fetchall(), columns=[d.name for d in cur.description])
def load(frames,target):
    conn=connect(target)
    try:
        conn.execute('BEGIN')
        # Recreate owned operational tables child-first. DuckDB cannot always
        # delete and reload FK-linked tables inside one transaction. Raw tables
        # remain stable, so analytics view dependencies survive each refresh.
        for table in reversed(TABLES): conn.execute(f'DROP TABLE IF EXISTS app.{table}')
        conn.execute(ddl())
        for table,df in frames.items():
            if target=='duckdb':
                conn.register('incoming',df)
                conn.execute(f'INSERT INTO app.{table} SELECT * FROM incoming')
                conn.unregister('incoming')
            elif len(df):
                values=[tuple(None if pd.isna(x) else x for x in row) for row in df.itertuples(index=False,name=None)]
                with conn.cursor() as cur:
                    cur.executemany(f'INSERT INTO app.{table} VALUES ({",".join(["%s"]*len(df.columns))})',values)
        conn.execute('CREATE SCHEMA IF NOT EXISTS raw')
        for table in TABLES:
            # Keep raw relations stable so downstream views survive refreshes.
            conn.execute(f'CREATE TABLE IF NOT EXISTS raw.{table} AS SELECT *, CURRENT_TIMESTAMP AS ingested_at FROM app.{table} WHERE 1=0')
            conn.execute(f'DELETE FROM raw.{table}')
            conn.execute(f'INSERT INTO raw.{table} SELECT *, CURRENT_TIMESTAMP FROM app.{table}')
        # Replay a small webhook subset to demonstrate staging deduplication.
        conn.execute('INSERT INTO raw.payment_attempts SELECT *, CURRENT_TIMESTAMP FROM app.payment_attempts WHERE attempt_id % 97=0')
        conn.execute('COMMIT')
    except Exception:
        conn.execute('ROLLBACK'); raise
    finally: conn.close()
