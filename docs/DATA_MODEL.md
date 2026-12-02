# Data model and contracts

The schemas `app`, `raw`, and `analytics` are separate logical layers in one physical database. The source schema uses primary keys, foreign keys and selected value checks. Raw tables intentionally allow replay duplicates. dbt staging restores the one-key grain; marts have explicit analytical grains.

## Relationships

```mermaid
erDiagram
    direction TB
    CUSTOMERS ||--|| SUBSCRIPTIONS : owns
    PRODUCTS ||--o{ SUBSCRIPTIONS : prices
    SUBSCRIPTIONS ||--o{ INVOICES : generates
    INVOICES ||--o{ PAYMENT_ATTEMPTS : charges
    INVOICES ||--o{ REFUNDS : adjusts
    INVOICES ||--o{ DISPUTES : contests
    INVOICES ||--o{ SUPPORT_TICKETS : concerns
    CUSTOMERS ||--o| EXPERIMENT_ASSIGNMENTS : enters
```

The diagram describes this simulator: one subscription per customer, at most one study enrollment per customer. Ticket-to-assignment linkage is additionally validated in dbt. `calendar` supplies a complete date spine.

## Source contracts

| Table | Grain / purpose | Primary key | Default rows |
|---|---|---|---:|
| `products` | One monthly-priced subscription product; USD only. | `product_id` | 3 |
| `customers` | One fictional account; signup-time country and acquisition attribution. | `customer_id` | 8,000 |
| `subscriptions` | One subscription per customer in this demo, with optional cancellation. | `subscription_id` | 8,000 |
| `invoices` | One monthly bill; amount due does not imply successful payment. | `invoice_id` | 36,017 |
| `payment_attempts` | One charge attempt; repeat attempts are separate events, not duplicate invoices. | `attempt_id` | 43,344 |
| `refunds` | One refund event against a successfully paid invoice; partial or full. | `refund_id` | 1,797 |
| `disputes` | One dispute case with open date, optional resolution date and current status. | `dispute_id` | 504 |
| `support_tickets` | One customer ticket linked to an invoice, with nullable response/resolution/CSAT. | `ticket_id` | 4,898 |
| `experiment_assignments` | One customer assignment; links to the index invoice and optional index ticket. | `assignment_id` | 4,839 |
| `calendar` | One date in the observation period, including dates with no activity. | `calendar_date` | 334 |

## Column inventory

See [executable DDL](../sql/operational_schema.sql) for complete types and constraints. All timestamps are timezone-naive UTC in this demo; incoming timezone conversion is not modeled. Every raw table adds `ingested_at`.

### `products`

`product_id`, `product_name`, `vertical`, `monthly_price_cents`.

### `customers`

`customer_id`, `signup_at`, `country`, `channel`, `campaign`.

### `subscriptions`

`subscription_id`, `customer_id`, `product_id`, `started_at`, `cancelled_at`, `cancel_reason`.

### `invoices`

`invoice_id`, `subscription_id`, `due_at`, `amount_cents`, `currency`.

### `payment_attempts`

`attempt_id`, `invoice_id`, `attempted_at`, `attempt_number`, `status`, `decline_code`, `amount_cents`, `fee_cents`.

### `refunds`

`refund_id`, `invoice_id`, `refunded_at`, `amount_cents`.

### `disputes`

`dispute_id`, `invoice_id`, `opened_at`, `resolved_at`, `status`, `amount_cents`, `fee_cents`.

### `support_tickets`

`ticket_id`, `customer_id`, `invoice_id`, `opened_at`, `first_response_at`, `resolved_at`, `reopened_at`, `category`, `csat`.

### `experiment_assignments`

`assignment_id`, `experiment_id`, `customer_id`, `invoice_id`, `ticket_id`, `assigned_at`, `variant`.

### `calendar`

`calendar_date`.

## Analytical contracts

| Model | Grain | Main use |
|---|---|---|
| `fct_invoices` | One invoice | Capture, retries, refunds, disputes and net collections |
| `fct_cash_events` | Event type + source ID | Signed cash changes on actual event dates |
| `fct_support` | One ticket | Response/resolution and SLA denominator |
| `fct_experiment_outcomes` | One assignment/customer | Mature ITT primary and guardrail outcomes |
| `mart_billing_daily` | Invoice date × product × country × channel | Additive KPI numerators/denominators |
| `mart_daily_cash` | One date, including zero days | Forecast training series |
| `mart_subscription_monthly` | Month × product | Opening active base, opening MRR and churn |
| `mart_acquisition_cohorts` | Signup month × channel × campaign | First-30-day cash per mature acquired customer |

## Modeling choices and invariants

- One invoice can have multiple attempts but at most one successful capture.
- No refund or dispute exists without a successful payment. In this simulator an invoice cannot have both a refund and a dispute.
- Refunds cannot exceed captured amounts; all price/currency arithmetic is cents/USD.
- A response cannot precede a ticket; a resolution cannot precede a response; a dispute cannot resolve before opening.
- Experiment assignment must match the invoice owner and, for support, the ticket owner. Failed-payment eligibility and event-time alignment are tested.
- Published cash sums reconcile to invoice-level collections minus open dispute exposure.
- Staging selects the latest ingestion of a key. Exact duplicate ties are benign; revision ordering and CDC deletes are future extensions.
- Source-key uniqueness plus not-null tests are supplemented by foreign-key relationships and business-invariant tests. These controls are targeted, not exhaustive production validation.
