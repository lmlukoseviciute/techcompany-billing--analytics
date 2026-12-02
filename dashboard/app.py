"""Run: streamlit run dashboard/app.py (from the repository root)."""
import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
st.set_page_config(page_title='TechCompany | Billing intelligence',page_icon='◈',layout='wide')
ROOT=Path(__file__).resolve().parents[1]
runtime=ROOT/'reports/runtime'
use_runtime=(runtime/'run_manifest.json').exists() and json.loads((runtime/'run_manifest.json').read_text()).get('status')=='success'
DATA=runtime if use_runtime else ROOT/'reports/snapshot'
if not (DATA/'run_manifest.json').exists():
    st.info('Run `python -m techcompany.pipeline` first.');st.stop()
manifest=json.loads((DATA/'run_manifest.json').read_text())
st.markdown('<div style="font-size:12px;letter-spacing:3px;color:#8fb6ab">TECHCOMPANY / ANALYTICS LAB</div>',unsafe_allow_html=True)
st.title('The subscription, beyond the sale.')
st.caption(f"Synthetic billing & support intelligence · Data through 30 November 2026 · Seed {manifest['seed']} · {manifest['target']} run")
st.info('Fictional portfolio data. Experiment effects and cash projections demonstrate methods; they are not evidence about a real business.')
@st.cache_data
def read(name, data_path, version):
    return pd.read_csv(Path(data_path)/f'{name}.csv')
def get(name): return read(name,str(DATA),(DATA/f'{name}.csv').stat().st_mtime_ns)
products={1:'MoveWell',2:'LearnLoop',3:'PlayNest'}
billing=get('mart_billing_daily');billing['invoice_date']=pd.to_datetime(billing.invoice_date)
support=get('fct_support')
st.sidebar.title('Explore the portfolio')
st.sidebar.caption('Filters apply to Billing and Support. Other tabs show the complete population to preserve experiment and forecasting definitions.')
selected=st.sidebar.multiselect('Products',list(products.values()),default=list(products.values()))
channels=st.sidebar.multiselect('Acquisition channels',sorted(billing.channel.unique()),default=sorted(billing.channel.unique()))
dates=st.sidebar.date_input('Invoice / ticket dates',value=(billing.invoice_date.min().date(),billing.invoice_date.max().date()))
pids=[p for p,name in products.items() if name in selected]
start,end=(pd.Timestamp(dates[0]),pd.Timestamp(dates[-1])) if dates else (billing.invoice_date.min(),billing.invoice_date.max())
b=billing[billing.product_id.isin(pids)&billing.channel.isin(channels)&billing.invoice_date.between(start,end)]
support['opened_at']=pd.to_datetime(support.opened_at)
s=support[support.product_id.isin(pids)&support.channel.isin(channels)&support.opened_at.between(start,end+pd.Timedelta(days=1),inclusive='left')]
colors=['#87c9b3','#e8b27b','#9eabd6','#c68c9e']
def chart(fig):
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',font_color='#e6ece9',margin=dict(l=12,r=12,t=40,b=12))
    st.plotly_chart(fig,use_container_width=True)
def rate(n,d):return n/d if d else 0
billing_tab,support_tab,retention_tab,exp_tab,forecast_tab=st.tabs(['01 · Billing & risk','02 · Support','03 · Retention & acquisition','04 · Experiments','05 · Forecast & scenarios'])
with billing_tab:
    if b.empty: st.warning('No invoices match these filters.')
    else:
        a,c,d,e=st.columns(4)
        a.metric('Captured payments',f"${b.captured_cents.sum()/100:,.0f}")
        c.metric('First-attempt success',f"{rate(b.first_attempt_successes.sum(),b.invoices.sum()):.1%}")
        d.metric('7-day retry recovery',f"{rate(b.recovered_invoices_7d.sum(),b.mature_failed_invoices.sum()):.1%}")
        e.metric('Open dispute exposure',f"${b.open_dispute_exposure_cents.sum()/100:,.0f}")
        st.caption('Invoice-cohort view: all observed outcomes are attached to the original due date. Recent cohorts have less time to accumulate refunds and disputes.')
        daily=b.groupby('invoice_date',as_index=False)[['captured_cents','net_collections_cents']].sum()
        for col in ['captured_cents','net_collections_cents']: daily[col]=daily[col]/100
        chart(px.line(daily,x='invoice_date',y=['captured_cents','net_collections_cents'],color_discrete_sequence=colors,labels={'value':'USD','invoice_date':'Invoice due date'},title='Collections by invoice cohort'))
        channel=b.groupby('channel',as_index=False)[['invoices','first_attempt_successes','refund_cents','captured_cents','disputes']].sum()
        channel['first_attempt_success_rate']=channel.first_attempt_successes/channel.invoices
        left,right=st.columns(2)
        with left: chart(px.bar(channel,x='channel',y='first_attempt_success_rate',color_discrete_sequence=colors,title='Payment success by acquisition channel'))
        with right: st.dataframe(channel,hide_index=True,use_container_width=True)
        st.download_button('Download filtered billing data',b.to_csv(index=False),'billing_filtered.csv','text/csv')
with support_tab:
    if s.empty: st.warning('No tickets match these filters.')
    else:
        a,c,d,e=st.columns(4)
        a.metric('Tickets',f'{len(s):,}')
        c.metric('Median first response',f'{s.first_response_hours.median():.1f} h')
        mature=s[s.mature_48h==1]
        d.metric('Resolved within 48 h',f'{mature.resolved_48h.mean():.1%}')
        e.metric('Unresolved at cutoff',f'{int(s.is_backlog.sum()):,}')
        st.caption('48-hour SLA uses all mature tickets, including unresolved tickets. Resolution-time percentiles use resolved tickets only; CSAT uses respondents only.')
        chart(px.histogram(s.dropna(subset=['resolution_hours']),x='resolution_hours',color='category',nbins=45,color_discrete_sequence=colors,title='Resolution time among closed tickets'))
        csat=s.csat.dropna()
        st.write(f"CSAT response coverage: {len(csat)/len(s):.1%}. Mean respondent score: {csat.mean():.2f}/5. Nonresponse may bias this score.")
        st.dataframe(s.groupby('category').agg(tickets=('ticket_id','count'),median_resolution_hours=('resolution_hours','median'),p90_resolution_hours=('resolution_hours',lambda x:x.quantile(.9))),use_container_width=True)
with retention_tab:
    st.caption('Full population. Opening-base churn excludes customers acquired during that month.')
    monthly=get('mart_subscription_monthly').groupby('month_start',as_index=False)[['opening_active','opening_base_cancellations','involuntary_cancellations','opening_mrr_cents']].sum()
    monthly['opening_base_churn']=monthly.opening_base_cancellations/monthly.opening_active.replace(0,float('nan'))
    chart(px.line(monthly,x='month_start',y='opening_base_churn',markers=True,color_discrete_sequence=colors,title='Monthly opening-base churn'))
    cohorts=get('mart_acquisition_cohorts')
    cohorts['cash_30d_per_customer_usd']=cohorts.cash_30d_per_customer_cents/100
    chart(px.line(cohorts,x='cohort_month',y='cash_30d_per_customer_usd',color='channel',color_discrete_sequence=colors,title='30-day cash per acquired customer · mature cohorts'))
    st.caption('Channel and creative comparisons are observational. No marketing spend is simulated, so CAC, ROAS and causal campaign uplift are deliberately not reported.')
with exp_tab:
    st.caption('Unfiltered intent-to-treat population. Only customers with complete 30-day observation enter outcome analysis. SRM uses every assignment.')
    exp=get('experiment_results')
    for _,r in exp.iterrows():
        st.subheader(r.experiment_id.replace('_',' ').title())
        st.warning(r.decision)
        if 'difference_pp' in r and pd.notna(r.difference_pp):
            a,c,d=st.columns(3)
            a.metric('Primary lift',f'{r.difference_pp:+.2f} pp')
            c.metric('Mature control / treatment',f'{r.n_control:,.0f} / {r.n_treatment:,.0f}')
            d.metric('Required per arm',f'{r.required_per_arm:,.0f}')
            st.write(f"97.5% interval: {r.ci_low_pp:+.2f} to {r.ci_high_pp:+.2f} pp. Guardrail upper 95% bound: {r.guardrail_ci_high_pp:+.2f} pp; allowed harm margin: {r.guardrail_margin_pp:.2f} pp.")
    st.dataframe(exp,hide_index=True,use_container_width=True)
with forecast_tab:
    metrics=json.loads((DATA/'forecast_metrics.json').read_text())
    a,c,d=st.columns(3)
    a.metric('Next 30 days · baseline',f"${metrics['forecast_30d_usd']:,.0f}")
    c.metric('Holdout daily MAE',f"${metrics['holdout_mae_usd']:,.0f}")
    d.metric('Holdout WAPE',f"{metrics['holdout_wape']:.1%}")
    daily=get('mart_daily_cash'); future=get('forecast')
    fig=go.Figure()
    fig.add_trace(go.Scatter(x=daily.cash_date,y=daily.net_cash_cents/100,name='Observed net cash',line=dict(color=colors[0])))
    fig.add_trace(go.Scatter(x=future.date,y=future.forecast_usd,name='Baseline forecast',line=dict(color=colors[1])))
    fig.add_trace(go.Scatter(x=future.date,y=future.residual_band_high_usd,name='Residual band',line=dict(width=0),showlegend=False))
    fig.add_trace(go.Scatter(x=future.date,y=future.residual_band_low_usd,fill='tonexty',fillcolor='rgba(232,178,123,.15)',line=dict(width=0),name='Descriptive residual band'))
    chart(fig)
    st.caption(metrics['band_note'])
    st.subheader('What if retry recovery improved?')
    st.dataframe(get('scenarios'),hide_index=True,use_container_width=True)
    st.caption('Hypothetical 0 / 3 / 6 pp recovery uplift, 5.5% full refund risk, 2% dispute loss risk, $15 dispute fee, 2.9% + $0.30 processing, $0.02 per eligible invoice. Simulation percentiles describe random outcomes under these fixed assumptions, not estimated treatment uncertainty.')
st.sidebar.divider()
st.sidebar.caption('Python · SQL · dbt · PostgreSQL / DuckDB · statistical experiments')
