"""Fail-fast batch orchestration. Run from the repository root."""
import argparse
import json
import logging
import os
import subprocess
import sys
import time
from pathlib import Path
from .storage import ROOT, connect, frame, load
from .generate import generate, END
from .experiments import analyze
from .forecast import forecast, scenarios
LOG=logging.getLogger(__name__)
EXPORTS=['fct_invoices','fct_support','fct_experiment_outcomes','mart_daily_cash','mart_billing_daily','mart_subscription_monthly','mart_acquisition_cohorts']
def run(target='duckdb',customers=8000,seed=42):
    started=time.perf_counter()
    out=ROOT/'reports/runtime';out.mkdir(parents=True,exist_ok=True)
    # A failed run cannot leave a previous manifest claiming success.
    manifest=out/'run_manifest.json'
    manifest.write_text(json.dumps({'status':'running','target':target}))
    LOG.info('Generating %s synthetic customers',customers)
    frames=generate(customers,seed)
    load(frames,target)
    env=os.environ.copy();env['DBT_SEND_ANONYMOUS_USAGE_STATS']='false'
    env['TECHCOMPANY_DUCKDB_PATH']=str(ROOT/'data/techcompany.duckdb')
    dbt=str(Path(sys.executable).parent/('dbt.exe' if os.name=='nt' else 'dbt'))
    for command in [['source','freshness'],['build'],['docs','generate']]:
        LOG.info('dbt %s', ' '.join(command))
        subprocess.run([dbt,*command,'--profiles-dir','.','--target',target],cwd=ROOT/'dbt',env=env,check=True)
    conn=connect(target)
    try:
        exports={name:frame(conn,f'SELECT * FROM analytics.{name}',target) for name in EXPORTS}
    finally: conn.close()
    for name,df in exports.items(): df.to_csv(out/f'{name}.csv',index=False)
    trials=analyze(exports['fct_experiment_outcomes']);trials.to_csv(out/'experiment_results.csv',index=False)
    future,cv,metrics=forecast(exports['mart_daily_cash'])
    future.to_csv(out/'forecast.csv',index=False);cv.to_csv(out/'forecast_cv.csv',index=False)
    (out/'forecast_metrics.json').write_text(json.dumps(metrics,indent=2))
    scenarios(exports['fct_invoices']).to_csv(out/'scenarios.csv',index=False)
    inv=exports['fct_invoices']
    summary={'customers':customers,'invoices':len(inv),'payment_attempts':len(frames['payment_attempts']),'tickets':len(frames['support_tickets']),'captured_usd':float(inv.captured_cents.sum()/100),'net_cash_usd':float(exports['mart_daily_cash'].net_cash_cents.sum()/100),'first_attempt_success_rate':float(inv.first_attempt_success.mean()),'disputes_observed':int(inv.dispute_count.sum()),'open_dispute_exposure_usd':float(inv.open_dispute_exposure_cents.sum()/100)}
    record={'status':'success','synthetic':True,'target':target,'seed':seed,'data_as_of':str(END),'elapsed_seconds':round(time.perf_counter()-started,2),'row_counts':{k:len(v) for k,v in frames.items()},'summary':summary}
    manifest.write_text(json.dumps(record,indent=2))
    LOG.info('Completed. Summary: %s',summary)
    return record

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target',choices=['duckdb','postgres'],default='duckdb')
    parser.add_argument('--customers',type=int,default=8000)
    parser.add_argument('--seed',type=int,default=42)
    args=parser.parse_args()
    if args.customers<100: parser.error('Use at least 100 customers for the analytical demo')
    logging.basicConfig(level=logging.INFO,format='%(levelname)s %(message)s')
    run(args.target,args.customers,args.seed)
if __name__=='__main__': main()
