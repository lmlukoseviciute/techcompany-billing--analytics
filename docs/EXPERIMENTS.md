# Experiment protocol and future study plan

This protocol describes a simulated study. Real participants were not exposed to interventions. The generator intentionally embeds effects; statistical significance does not validate those assumptions.

## Shared rules

- Unit: customer, not payment attempt or ticket. Each customer enters at most one study and has one index invoice/ticket.
- Enrollment: first eligible event on or after 1 March 2026, through 30 November 2026. The earlier period supplies baseline operations.
- Allocation: SHA-256 of `42:experiment_id:customer_id`, first byte below 128 means treatment. This salt is independent of the configurable data-generation seed and remains stable across reruns.
- Design: 50/50 assignment, two-sided primary tests, fixed enrollment cutoff and 30-day follow-up. Late assignments are excluded from outcomes by an arm-independent calendar rule; SRM uses all assignments.
- In a real study, wait for the full follow-up period after enrollment closes. This snapshot deliberately shows right-censored assignments.
- Intent-to-treat: retain all mature assigned customers, even those with no recovery or resolution. No per-protocol dropping of failures.
- Two primary tests form a family. Sample size and Newcombe confidence intervals use alpha 0.025 per test (Bonferroni). Also report Fisher exact raw and Holm-adjusted p-values. The interval decision is conservative relative to Holm.
- Power: 80%, two-sided, equal arms; normal-approximation planning with Cohen's h. Round sample size up. This powers the primary metric only; guardrails may need more data.
- SRM: chi-square goodness-of-fit against equal allocation, p < 0.001 blocks interpretation. Small/empty arms yield insufficient-data output rather than a rollout decision.
- No interim peeking, repeated-significance stopping, post-hoc subgroup selection or removal of adverse outcomes.
- Positive simulation status requires planned sample size in both arms, no SRM, primary interval lower bound > 0, and guardrail upper 95% two-sided interval bound below the allowed margin. A pass would justify a real-world validation study, never automatic rollout.

## Study 1: Smart retry

| Item | Definition |
|---|---|
| Hypothesis | Changing retry handling can improve recovery for an initially declined invoice |
| Eligible population | Customer with an initially failed invoice, not already enrolled elsewhere |
| Control | Retry attempts on days 3 and 6; day-3 recovery probability 0.40 |
| Treatment | Same retry dates, simulated smarter handling raises day-3 probability to 0.53 |
| Secondary retry | Day-6 recovery probability 0.18 if still unpaid, both arms |
| Primary | Index invoice successfully paid within seven days of assignment |
| Baseline / MDE | 50% / 5 percentage points |
| Required sample | 1,895 mature customers per arm under configured assumptions |
| Guardrail | Any refund or dispute opened within 30 days, per assigned customer |
| Harm margin | Treatment increase below 2 percentage points |
| Commercial follow-up | Net incremental cash after fees, longer dispute window, cancellation effects and customer complaints |

This simulates an effect on an index invoice only; later invoices return to ordinary generation. It does not implement a production retry optimizer or attempt charging real cards. A real retry study must define eligible decline reasons and processor restrictions before launch.

## Study 2: Guided support

| Item | Definition |
|---|---|
| Hypothesis | Better billing guidance can reduce time to resolution |
| Eligible population | First eligible ticket from a customer not enrolled in another trial |
| Control | Lognormal resolution duration, log-mean 3.65 and sigma 0.8 hours |
| Treatment | Lognormal duration, log-mean 3.35 and sigma 0.8; minimum 9 hours |
| Primary | Index ticket resolved within 48 hours of assignment |
| Baseline / MDE | 60% / 5 percentage points |
| Required sample | 1,781 mature customers per arm |
| Guardrail | Ticket reopened within seven days of assignment, per assigned customer |
| Harm margin | Treatment increase below 2 percentage points |
| Commercial follow-up | CSAT response bias, unresolved backlog, 30-day repeat contacts, support cost per customer |

The reopening denominator is every assigned customer, not just resolved tickets. Faster closure creates more opportunity for a reopening within seven days; that is part of this chosen customer-level guardrail, not a claim about conditional resolution quality. A later study could separately measure 7-day reopening after resolution, with additional follow-up.

## Interpreting results

1. Inspect enrollment and SRM before looking at effects.
2. Confirm complete follow-up and expected denominators.
3. Compare absolute rates, effect size and interval, not p-value alone.
4. Check sample-size target and guardrail non-inferiority.
5. Convert a plausible lift into net economic impact with a separate scenario model.
6. State the decision, remaining uncertainty and next evidence needed.

The checked-in simulation yields positive primary differences but HOLD decisions for both studies. See the executive report for exact counts and uncertainty.

## Later experiments to add

| Study | Assignment | Primary outcome | Guardrails | Key design issue |
|---|---|---|---|---|
| Renewal reminder clarity | Customer before renewal | 60-day net cash per assigned customer | Disputes, refund requests, opt-outs | Disclosure may reduce short-term collections while improving trust |
| Refund self-service | Customer requesting help | Resolved billing issue within 24 h | Total refunds, repeat contacts, CSAT coverage | Include all eligible requests, not only completed flows |
| Payment-method update prompt | Customer with eligible decline | Paid within 14 days | Complaints, cancellation, duplicate charges | Exclude unrecoverable/blocked decline categories |
| Cancellation experience | Customer entering cancel flow | 60-day customer outcome and net cash | Ease of cancellation, complaints, disputes | Do not optimize retention by obstructing cancellation |
| Marketing message clarity | Visitor/customer at acquisition | 60-day net cash per acquired customer | Refund/dispute incidence, support contact rate | Stable attribution, acquisition mix and enough follow-up |

Before implementing another trial: write the hypothesis and primary metric, freeze eligibility and assignment, calculate sample size, estimate recruitment duration, define logging and observation windows, run an A/A test, review balance, then launch with a fixed analysis plan. Longer dispute windows should replace the short portfolio window for real risk decisions.
