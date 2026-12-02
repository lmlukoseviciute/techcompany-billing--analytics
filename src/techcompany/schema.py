"""Portable operational SQL schema; integer amounts are USD cents."""
TABLES = {
 "products": "product_id INTEGER PRIMARY KEY, product_name VARCHAR NOT NULL, vertical VARCHAR NOT NULL, monthly_price_cents INTEGER NOT NULL CHECK(monthly_price_cents > 0)",
 "customers": "customer_id INTEGER PRIMARY KEY, signup_at TIMESTAMP NOT NULL, country VARCHAR NOT NULL, channel VARCHAR NOT NULL, campaign VARCHAR NOT NULL",
 "subscriptions": "subscription_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES app.customers(customer_id), product_id INTEGER NOT NULL REFERENCES app.products(product_id), started_at TIMESTAMP NOT NULL, cancelled_at TIMESTAMP, cancel_reason VARCHAR",
 "invoices": "invoice_id INTEGER PRIMARY KEY, subscription_id INTEGER NOT NULL REFERENCES app.subscriptions(subscription_id), due_at TIMESTAMP NOT NULL, amount_cents INTEGER NOT NULL CHECK(amount_cents > 0), currency VARCHAR NOT NULL CHECK(currency = 'USD')",
 "payment_attempts": "attempt_id INTEGER PRIMARY KEY, invoice_id INTEGER NOT NULL REFERENCES app.invoices(invoice_id), attempted_at TIMESTAMP NOT NULL, attempt_number INTEGER NOT NULL, status VARCHAR NOT NULL CHECK(status IN ('succeeded','declined')), decline_code VARCHAR, amount_cents INTEGER NOT NULL, fee_cents INTEGER NOT NULL CHECK(fee_cents >= 0)",
 "refunds": "refund_id INTEGER PRIMARY KEY, invoice_id INTEGER NOT NULL REFERENCES app.invoices(invoice_id), refunded_at TIMESTAMP NOT NULL, amount_cents INTEGER NOT NULL CHECK(amount_cents > 0)",
 "disputes": "dispute_id INTEGER PRIMARY KEY, invoice_id INTEGER NOT NULL REFERENCES app.invoices(invoice_id), opened_at TIMESTAMP NOT NULL, resolved_at TIMESTAMP, status VARCHAR NOT NULL CHECK(status IN ('won','lost','open')), amount_cents INTEGER NOT NULL, fee_cents INTEGER NOT NULL",
 "support_tickets": "ticket_id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES app.customers(customer_id), invoice_id INTEGER NOT NULL REFERENCES app.invoices(invoice_id), opened_at TIMESTAMP NOT NULL, first_response_at TIMESTAMP, resolved_at TIMESTAMP, reopened_at TIMESTAMP, category VARCHAR NOT NULL, csat INTEGER CHECK(csat BETWEEN 1 AND 5)",
 "experiment_assignments": "assignment_id INTEGER PRIMARY KEY, experiment_id VARCHAR NOT NULL, customer_id INTEGER NOT NULL REFERENCES app.customers(customer_id), invoice_id INTEGER NOT NULL REFERENCES app.invoices(invoice_id), ticket_id INTEGER, assigned_at TIMESTAMP NOT NULL, variant VARCHAR NOT NULL CHECK(variant IN ('control','treatment')), UNIQUE(experiment_id, customer_id)",
 "calendar": "calendar_date DATE PRIMARY KEY"
}
KEYS = {t: d.split()[0] for t,d in TABLES.items()}
def ddl():
 return 'CREATE SCHEMA IF NOT EXISTS app;\n' + '\n'.join(f'CREATE TABLE IF NOT EXISTS app.{t} ({d});' for t,d in TABLES.items())
