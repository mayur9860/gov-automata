# Research Report: Governance Maturity & Algorithmic Accountability in Open Systems

**Context:** Information Systems · IIM Research Internship Application  
**Data:** 48 OSS repositories · 100 PRs each · GitHub API · May 2026

---

## What We Studied

Does formal governance rigor in open-source repos reduce risks from bot automation — or just slow things down? We built a pipeline to find out empirically.

**Model tested:**
```
avg_governance_latency ~ β₀ + β₁(Rigor_Index) + β₂(Bot_Ratio) + β₃(Rigor × Bot) + ε
```

---

## How We Measured It

- **Rigor_Index** — keyword density in `GOVERNANCE.md` (weighted: approval/audit = 3, consensus = 2, delegation = 1), normalized by doc length
- **Bot_Ratio** — share of last 100 closed PRs authored by `dependabot`, `renovate`, `greenkeeper`, or `[bot]` accounts
- **Quality_Metric** — average hours from PR open → merge, used as a proxy for review thoroughness

---

## Key Findings

### Governance documentation is rare

- 26 of 48 repos (54%) have a Rigor Index of exactly 0 — no formal control language anywhere
- Only 7 repos have an explicit `GOVERNANCE.md`; the rest fall back to README or nothing
- Highest scores: `nodejs/node` (3.16), `etcd-io/etcd` (3.02), `apache/airflow` (1.86)

### Bot delegation is uneven and extreme

![Bot Delegation by Repository](chart_bot_ratio.png)

- `tensorflow/tensorflow` — 100% of sampled PRs were bot-authored, Rigor Index just 0.47
- `apache/superset` (51%), `grpc/grpc` (45%), `mui/material-ui` (43%) also heavily automated
- Large projects like `kubernetes`, `pytorch`, `django` had zero bot PRs in the sample

### Rigor doesn't predict latency

![Governance Rigor vs Review Latency](chart_scatter_rigor_latency.png)

- Slowest repos: `curl` (208h), `apache/echarts` (194h), `apache/hadoop` (184h) — all Rigor ≈ 0
- Fastest repos: `pytorch` (3h), `vscode` (3.3h) — also Rigor ≈ 0
- High-rigor repos (`nodejs/node` 57h, `etcd` 36h) sit in the middle — no pattern either way

---

## Regression Results

![OLS Regression Output](chart_regression_coefficients.png)

| Variable | Coefficient | p-value | Significant? |
|---|---|---|---|
| Intercept | +109.5 hrs | 0.014 | ✓ |
| Rigor Index (β₁) | −44.0 hrs | 0.546 | ✗ |
| Bot Ratio (β₂) | −199.0 hrs | 0.454 | ✗ |
| Rigor × Bot (β₃) | +134.2 hrs | 0.726 | ✗ |

**R² = 0.025 · F = 0.36 · p(F) = 0.781 · n = 47**

The model explains just 2.5% of variance in merge latency. None of the three predictors reach significance — only the intercept does (baseline avg ≈ 109h), which isn't meaningful on its own.

---

## Why the Null Result Still Matters

- **Written policy ≠ enforced policy.** Rigor Index measures what's documented, not what reviewers actually do.
- **Latency is a noisy proxy.** Merge time reflects timezone overlap, queue depth, and team convention — not governance quality. CVE counts or bug rates would be more informative.
- **Underpowered for the interaction test.** Extreme outliers (skew = 6.04, kurtosis = 39.85) and n = 47 can't reliably detect a subtle rigor × bot effect. Need ~150–200 observations.
- **The Accountability Gap is structurally visible anyway.** `tensorflow` — 100% bot traffic, low rigor, fast merges — is exactly the failure mode the theory predicts. The regression can't capture it without a quality outcome variable.

---

## Hypotheses

| Hypothesis | Result |
|---|---|
| H1 — Rigor predicts lower latency | ✗ Not supported (p = 0.546) |
| H2 — High bot ratio predicts lower latency | ✗ Not supported (p = 0.454) |
| H3 — Rigor moderates the bot effect | ✗ Not supported (p = 0.726) |
| H4 — Accountability Gap exists structurally | ✓ Descriptively — tensorflow exemplifies it |

---

## Limitations

- Rigor Index counts governance language density, not quality — prescriptive and aspirational text score the same
- No direct quality signal available; latency is an imperfect substitute for code quality
- Bot detection misses custom-named bots and GitHub Actions workflows
- OLS assumptions likely violated — log-transformed or robust regression would be more appropriate

## Next Steps

- Re-run with log-transformed latency to address the heavy right tail
- Integrate GitHub Security Advisories (CVE counts) as a direct quality outcome
- Expand to n ≥ 150 to power the interaction test
- Use sentence transformers to distinguish prescriptive vs aspirational governance language

---

*Pipeline: `policy_miner.py` → `pr_analytics_engine.py` → `econometric_model.py` · statsmodels OLS*
