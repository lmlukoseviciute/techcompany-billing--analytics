"""Fixed-horizon intent-to-treat analysis; never an auto-rollout recommendation."""
import math
import numpy as np
import pandas as pd
from scipy.stats import chisquare, fisher_exact
from statsmodels.stats.proportion import confint_proportions_2indep, proportion_effectsize
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.multitest import multipletests
SPECS = {
 'smart_retry': {'baseline':.50,'mde':.05,'guardrail_margin':.02,'primary':'Recovered within 7 days','guardrail':'Refund or dispute within 30 days'},
 'guided_support': {'baseline':.60,'mde':.05,'guardrail_margin':.02,'primary':'Resolved within 48 hours','guardrail':'Reopened within 7 days of assignment'}
}
def sample_size(baseline,mde,alpha=.025,power=.8):
    effect=abs(proportion_effectsize(baseline,baseline+mde))
    return math.ceil(NormalIndPower().solve_power(effect_size=effect,alpha=alpha,power=power,ratio=1))
def binary_comparison(treatment,control,alpha=.025):
    nt,nc=len(treatment),len(control)
    if not nt or not nc: raise ValueError('Both randomized arms need observations')
    st,sc=int(sum(treatment)),int(sum(control))
    lo,hi=confint_proportions_2indep(st,nt,sc,nc,method='newcomb',compare='diff',alpha=alpha)
    p=fisher_exact([[st,nt-st],[sc,nc-sc]]).pvalue
    return {'control_rate':sc/nc,'treatment_rate':st/nt,'difference_pp':100*(st/nt-sc/nc),'ci_low_pp':100*float(lo),'ci_high_pp':100*float(hi),'p_value':float(p)}
def analyze(df):
    results=[]
    for exp,spec in SPECS.items():
        all_rows=df[df.experiment_id==exp]
        if all_rows.customer_id.duplicated().any(): raise ValueError('Repeated randomization units')
        mature=all_rows[all_rows.mature_30d==1]
        counts=all_rows.variant.value_counts().reindex(['control','treatment'],fill_value=0)
        srm=float(chisquare(counts).pvalue) if counts.sum() else None
        c=mature[mature.variant=='control'];t=mature[mature.variant=='treatment']
        need=sample_size(spec['baseline'],spec['mde'])
        row={'experiment_id':exp,'n_control':len(c),'n_treatment':len(t),'excluded_immature':len(all_rows)-len(mature),'required_per_arm':need,'srm_p_value':srm}
        if not len(c) or not len(t):
            results.append({**row,'decision':'INSUFFICIENT DATA','p_value':1.0});continue
        primary=binary_comparison(t.primary_success,c.primary_success)
        guard=binary_comparison(t.guardrail_event,c.guardrail_event,alpha=.05)
        row.update(primary)
        row.update({'guardrail_difference_pp':guard['difference_pp'],'guardrail_ci_high_pp':guard['ci_high_pp'],'guardrail_margin_pp':100*spec['guardrail_margin']})
        reasons=[]
        if srm<.001: reasons.append('sample ratio mismatch')
        if min(len(c),len(t))<need: reasons.append('below planned sample size')
        if primary['ci_low_pp']<=0: reasons.append('primary effect uncertain')
        if guard['ci_high_pp']>=100*spec['guardrail_margin']: reasons.append('guardrail safety inconclusive')
        row['decision']='HOLD: '+ '; '.join(reasons) if reasons else 'PROMISING SIMULATION: validate in a real trial'
        results.append(row)
    adjusted=multipletests([r['p_value'] for r in results],method='holm')[1]
    for r,p in zip(results,adjusted): r['holm_adjusted_p_value']=float(p)
    return pd.DataFrame(results)
