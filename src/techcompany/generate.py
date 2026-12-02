"""Seeded synthetic events, not a reconstruction of any company's database."""
import hashlib
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from .schema import TABLES
START = datetime(2026, 1, 1)
END = datetime(2026, 11, 30, 23, 59, 59)

def arm(customer_id, experiment):
    value = hashlib.sha256(f"42:{experiment}:{customer_id}".encode()).digest()
    return 'treatment' if value[0] < 128 else 'control'

def generate(n=8000, seed=42):
    rng = np.random.default_rng(seed)
    rows = {k: [] for k in TABLES}
    def add(table, **values):
        rows[table].append(values)
        return values
    for p, name, vertical, price in [(1,'MoveWell','Health',1999),(2,'LearnLoop','Education',2499),(3,'PlayNest','Entertainment',1499)]:
        add('products',product_id=p,product_name=name,vertical=vertical,monthly_price_cents=price)
    invoice_id = attempt_id = ticket_id = assignment_id = 0
    for c in range(1,n+1):
        signup = START + timedelta(days=int(rng.integers(0,305)),hours=int(rng.integers(0,24)))
        channel = str(rng.choice(['organic','paid_search','paid_social','affiliate'], p=[.3,.25,.3,.15]))
        product = int(rng.integers(1,4)); price = {1:1999,2:2499,3:1499}[product]
        add('customers',customer_id=c,signup_at=signup,country=str(rng.choice(['US','GB','DE','SE'])),channel=channel,campaign=channel+('_new_creative' if signup>=datetime(2026,7,1) else '_evergreen'))
        sub = add('subscriptions',subscription_id=c,customer_id=c,product_id=product,started_at=signup,cancelled_at=None,cancel_reason=None)
        enrolled = False
        due = signup
        while due <= END:
            invoice_id += 1
            inv = invoice_id
            add('invoices',invoice_id=inv,subscription_id=c,due_at=due,amount_cents=price,currency='USD')
            risk = .12 + .07*(channel=='affiliate') + .04*(channel=='paid_social' and signup>=datetime(2026,7,1))
            failed = rng.random() < risk
            eligible = failed and not enrolled and due>=datetime(2026,3,1)
            variant = arm(c,'smart_retry') if eligible else 'control'
            if eligible:
                assignment_id+=1; enrolled=True
                add('experiment_assignments',assignment_id=assignment_id,experiment_id='smart_retry',customer_id=c,invoice_id=inv,ticket_id=None,assigned_at=due,variant=variant)
            paid_at = None
            attempts = [(due,not failed)]
            if failed:
                retry_at = due+timedelta(days=3)
                recovered = rng.random() < (.53 if variant=='treatment' and eligible else .40)
                if retry_at<=END: attempts.append((retry_at,recovered))
                if not recovered and due+timedelta(days=6)<=END:
                    attempts.append((due+timedelta(days=6),rng.random()<.18))
            for k,(at,success) in enumerate(attempts,1):
                attempt_id+=1
                add('payment_attempts',attempt_id=attempt_id,invoice_id=inv,attempted_at=at,attempt_number=k,status='succeeded' if success else 'declined',decline_code=None if success else str(rng.choice(['insufficient_funds','do_not_honor','expired_card'])),amount_cents=price,fee_cents=round(price*.029)+30 if success else 0)
                if success: paid_at=at
            if paid_at:
                lossdraw=rng.random()
                if lossdraw<.055:
                    at=paid_at+timedelta(days=int(rng.integers(1,22)))
                    if at<=END: add('refunds',refund_id=len(rows['refunds'])+1,invoice_id=inv,refunded_at=at,amount_cents=price if rng.random()<.8 else price//2)
                elif lossdraw<.072 + .008*(channel=='affiliate'):
                    opened=paid_at+timedelta(days=int(rng.integers(7,46)))
                    resolved=opened+timedelta(days=int(rng.integers(10,31)))
                    if opened<=END:
                        status=str(rng.choice(['won','lost'],p=[.3,.7])) if resolved<=END else 'open'
                        add('disputes',dispute_id=len(rows['disputes'])+1,invoice_id=inv,opened_at=opened,resolved_at=resolved if resolved<=END else None,status=status,amount_cents=price,fee_cents=1500)
            if rng.random()<(.48 if failed else .085):
                ticket_id+=1
                opened=due+timedelta(hours=int(rng.integers(1,36)))
                if opened<=END:
                    # Enrol only customers not already in either trial: no simultaneous treatments.
                    support_eligible=not enrolled and opened>=datetime(2026,3,1)
                    v=arm(c,'guided_support') if support_eligible else 'control'
                    if support_eligible:
                        enrolled=True; assignment_id+=1
                        add('experiment_assignments',assignment_id=assignment_id,experiment_id='guided_support',customer_id=c,invoice_id=inv,ticket_id=ticket_id,assigned_at=opened,variant=v)
                    hours=float(rng.lognormal(3.35 if v=='treatment' and support_eligible else 3.65,.8))
                    response=opened+timedelta(hours=float(rng.uniform(.25,8)))
                    resolved=opened+timedelta(hours=max(hours,9))
                    reopened=resolved+timedelta(days=2) if rng.random()<.09 else None
                    add('support_tickets',ticket_id=ticket_id,customer_id=c,invoice_id=inv,opened_at=opened,first_response_at=response if response<=END else None,resolved_at=resolved if resolved<=END else None,reopened_at=reopened if reopened and reopened<=END else None,category='payment_failed' if failed else str(rng.choice(['refund_request','cancellation','billing_question'])),csat=int(rng.integers(2,6)) if resolved<=END and rng.random()<.35 else None)
            cancel_at=due+timedelta(days=10)
            if cancel_at<=END and ((not paid_at) or rng.random()<.055):
                sub['cancelled_at']=cancel_at; sub['cancel_reason']='involuntary' if not paid_at else 'voluntary'
                break
            due=(pd.Timestamp(due)+pd.DateOffset(months=1)).to_pydatetime()
    for date in pd.date_range(START.date(),END.date()): add('calendar',calendar_date=date.date())
    from .storage import columns
    return {t: pd.DataFrame(v, columns=columns(t)) for t,v in rows.items()}
