-- Open disputes are debited cash but remain exposure in the invoice collection view.
select 1 as mismatch
where abs((select coalesce(sum(net_cash_cents),0) from {{ ref('fct_cash_events') }}) -
 (select coalesce(sum(net_collections_cents-open_dispute_exposure_cents),0) from {{ ref('fct_invoices') }})) > 0
