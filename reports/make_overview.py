"""Optional: pip install matplotlib; python reports/make_overview.py."""
from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
P=Path(__file__).resolve().parent
s=json.loads((P/'snapshot/run_manifest.json').read_text())['summary']
d=pd.read_csv(P/'snapshot/mart_daily_cash.csv',parse_dates=['cash_date'])
e=pd.read_csv(P/'snapshot/experiment_results.csv')
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':'#e6ece9','axes.labelcolor':'#c3d2cb','xtick.color':'#94a9a0','ytick.color':'#94a9a0','axes.edgecolor':'#34433e','axes.facecolor':'#152326','figure.facecolor':'#10191c','font.size':10})
fig=plt.figure(figsize=(14,8),dpi=160)
fig.text(.06,.94,'TECHCOMPANY / ANALYTICS LAB',color='#87c9b3',fontsize=11)
fig.text(.06,.88,'The subscription, beyond the sale.',fontsize=25,weight='bold')
fig.text(.06,.835,'Synthetic portfolio data  •  January–November 2026  •  Python + SQL + dbt',color='#94a9a0',fontsize=11)
for x,label,value in [(.06,'CUSTOMERS',f"{s['customers']:,}"),(.29,'INVOICES',f"{s['invoices']:,}"),(.52,'NET CASH',f"${s['net_cash_usd']:,.0f}"),(.75,'FIRST-ATTEMPT SUCCESS',f"{s['first_attempt_success_rate']:.1%}")]:
 fig.text(x,.76,label,fontsize=9,color='#94a9a0');fig.text(x,.705,value,fontsize=24,color='#e6ece9')
a=fig.add_axes([.07,.27,.54,.35])
a.plot(d.cash_date,d.net_cash_cents/100,color='#87c9b3',alpha=.38,lw=1)
a.plot(d.cash_date,(d.net_cash_cents/100).rolling(14).mean(),color='#87c9b3',lw=2)
a.set_title('Daily net cash · 14-day rolling average',loc='left',pad=18,fontsize=12,color='#e6ece9')
a.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'${x/1000:.1f}k'))
a.grid(axis='y',color='#34433e',alpha=.4);a.spines[['top','right']].set_visible(False)
b=fig.add_axes([.70,.31,.23,.26])
b.errorbar(e.difference_pp,[1,0],xerr=[e.difference_pp-e.ci_low_pp,e.ci_high_pp-e.difference_pp],fmt='o',color='#e8b27b',capsize=6,markersize=7)
b.set_yticks([1,0],['Smart retry','Guided support']);b.set_xlim(0,22);b.set_ylim(-.5,1.5)
b.set_xlabel('Primary lift · percentage points');b.set_title('97.5% confidence intervals',pad=20,fontsize=12,color='#e6ece9')
b.spines[['top','right']].set_visible(False);b.grid(axis='x',color='#34433e',alpha=.4)
fig.text(.06,.16,'BOTH EXPERIMENTS: HOLD',color='#e8b27b',fontsize=13,weight='bold')
fig.text(.06,.115,'Positive primary outcomes do not clear sample-size and guardrail requirements.',fontsize=12)
fig.text(.06,.065,'Invented data and simulated interventions. These results are not evidence about a real business.',fontsize=10,color='#94a9a0')
fig.savefig(P/'overview.png',facecolor=fig.get_facecolor())
