"""Transparent baselines with development folds, then an untouched 28-day holdout."""
import numpy as np
import pandas as pd

def predict(train,dates,model):
    recent=train.tail(28)
    if model=='trailing_mean': return np.repeat(recent.net_cash_cents.mean(),len(dates))
    means=recent.groupby(recent.cash_date.dt.dayofweek).net_cash_cents.mean()
    return np.array([means.get(d.dayofweek,recent.net_cash_cents.mean()) for d in dates])
def forecast(daily):
    daily=daily.copy().sort_values('cash_date')
    daily['cash_date']=pd.to_datetime(daily.cash_date)
    if len(daily)<112: raise ValueError('At least 112 daily observations required')
    dev=daily.iloc[:-28];holdout=daily.iloc[-28:]
    scores=[]
    for model in ['trailing_mean','weekday_mean']:
        for offset in [42,28,14]:
            train=dev.iloc[:-offset];valid=dev.iloc[len(dev)-offset:len(dev)-offset+14]
            error=valid.net_cash_cents.to_numpy()-predict(train,valid.cash_date,model)
            scores.append({'model':model,'fold_start':str(valid.cash_date.iloc[0].date()),'mae_usd':float(np.mean(abs(error))/100)})
    cv=pd.DataFrame(scores)
    chosen=cv.groupby('model').mae_usd.mean().idxmin()
    hp=predict(dev,holdout.cash_date,chosen)
    errors=holdout.net_cash_cents.to_numpy()-hp
    # Descriptive residual band: not a calibrated predictive interval.
    spread=float(np.quantile(abs(errors),.90))
    future=pd.date_range(daily.cash_date.max()+pd.Timedelta(days=1),periods=30)
    point=predict(daily,future,chosen)
    output=pd.DataFrame({'date':future,'forecast_usd':point/100,'residual_band_low_usd':(point-spread)/100,'residual_band_high_usd':(point+spread)/100})
    metrics={'selected_model':chosen,'holdout_days':28,'holdout_mae_usd':float(np.mean(abs(errors))/100),'holdout_wape':float(np.sum(abs(errors))/np.sum(abs(holdout.net_cash_cents))),'forecast_30d_usd':float(point.sum()/100),'band_note':'Point forecast +/- empirical 90th percentile absolute holdout error; not calibrated, not a financial commitment.'}
    return output,cv,metrics

def scenarios(invoices,seed=91):
    # Separate hypothetical assumptions from measured trial effects.
    rng=np.random.default_rng(seed)
    recent=invoices[pd.to_datetime(invoices.due_at)>=pd.Timestamp('2026-11-01')]
    failures=int((recent.first_attempt_success==0).sum())
    avg=float(recent.amount_cents.mean()/100)
    rows=[]
    for uplift in [0,.03,.06]:
        additional=rng.binomial(failures,uplift,size=10000)
        refunds=rng.binomial(additional,.055)
        disputes=rng.binomial(additional,.02)
        delta=(additional-refunds-disputes)*avg-additional*(.029*avg+.30)-disputes*15-failures*.02
        rows.append({'assumed_recovery_uplift_pp':uplift*100,'eligible_failed_invoices':failures,'mean_incremental_net_usd':float(delta.mean()),'simulation_p05_usd':float(np.quantile(delta,.05)),'simulation_p95_usd':float(np.quantile(delta,.95))})
    return pd.DataFrame(rows)
