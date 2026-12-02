import pandas as pd
import pytest
from techcompany.generate import generate, arm
from techcompany.experiments import binary_comparison, analyze, sample_size
from techcompany.forecast import forecast

def test_seed_and_assignment_reproducibility():
    a,b=generate(100,42),generate(100,42)
    for key in a: pd.testing.assert_frame_equal(a[key],b[key])
    assert arm(10,'smart_retry')==arm(10,'smart_retry')
    assert not a['experiment_assignments'].customer_id.duplicated().any()

def test_payment_and_temporal_invariants():
    f=generate(300,42)
    successes=f['payment_attempts'].query("status == 'succeeded'")
    assert not successes.invoice_id.duplicated().any()
    assert set(f['refunds'].invoice_id)<=set(successes.invoice_id)
    assert set(f['disputes'].invoice_id)<=set(successes.invoice_id)
    assert not set(f['refunds'].invoice_id)&set(f['disputes'].invoice_id)
    for df in f.values():
        for col in df:
            if col.endswith('_at'):
                assert (pd.to_datetime(df[col].dropna())<=pd.Timestamp('2026-11-30 23:59:59')).all()

def test_known_effect_and_zero_event_boundary():
    r=binary_comparison([1]*70+[0]*30,[1]*50+[0]*50)
    assert r['difference_pp']==pytest.approx(20)
    assert r['ci_low_pp']>0
    z=binary_comparison([0]*100,[0]*100)
    assert z['p_value']==1
    assert z['ci_high_pp']>0  # Zero observed harm is not proof of no harm.
    assert sample_size(.5,.05)>1500

def test_missing_arm_and_immature_excluded():
    df=pd.DataFrame([{'experiment_id':'smart_retry','customer_id':i,'variant':'control','mature_30d':int(i>0),'primary_success':0,'guardrail_event':0} for i in range(10)])
    r=analyze(df).set_index('experiment_id').loc['smart_retry']
    assert r.n_control==9
    assert r.excluded_immature==1
    assert r.decision=='INSUFFICIENT DATA'

def test_forecast_does_not_choose_model_using_holdout():
    d=pd.DataFrame({'cash_date':pd.date_range('2026-01-01',periods=150),'net_cash_cents':[1000+(i%7)*100 for i in range(150)]})
    _,cv1,m1=forecast(d)
    d.loc[d.index[-28:],'net_cash_cents']=999999
    _,cv2,m2=forecast(d)
    pd.testing.assert_frame_equal(cv1,cv2)
    assert m1['selected_model']==m2['selected_model']
