# Governance Maturity & Algorithmic Accountability in Open Systems

> Empirical study of IT governance rigor and bot-driven automation across 48 open-source repositories — using GitHub API data, NLP-based document scoring, and OLS regression.

---

## What This Is

Modern OSS repositories increasingly delegate routine work to automated agents (Dependabot, Renovate, etc.). This raises a governance question: does strict oversight actually improve outcomes, or does it just slow things down?

This pipeline collects real data, scores it, and runs econometrics to find out. The full findings and analysis are in [`Research_Report.md`](Research_Report.md).

---

## Pipeline

```
policy_miner.py          →   Scores GOVERNANCE.md for rigor (keyword heuristics)
pr_analytics_engine.py   →   Extracts bot ratios and merge latency from PR logs
econometric_model.py     →   OLS regression with interaction term
main.py                  →   Orchestrates all three
```

**Variables produced:**

| Variable | Source | Description |
|---|---|---|
| `Rigor_Index` | `policy_miner.py` | Weighted keyword density in governance docs |
| `Bot_Ratio` | `pr_analytics_engine.py` | Share of PRs by automated agents |
| `Quality_Metric` | `pr_analytics_engine.py` | Avg. hours from PR open → merge |

**Regression formula:**
```
Quality_Metric ~ β₀ + β₁(Rigor_Index) + β₂(Bot_Ratio) + β₃(Rigor_Index × Bot_Ratio) + ε
```

---

## Setup

```bash
git clone https://github.com/your-username/governance-algorithmic-accountability
cd governance-algorithmic-accountability
pip install pandas statsmodels requests numpy python-dotenv matplotlib
```

Add a `.env` file:
```
GITHUB_TOKEN=your_personal_access_token_here
```

Run the full pipeline:
```bash
python main.py
```

Or run steps individually:
```bash
python policy_miner.py        # governance scoring
python pr_analytics_engine.py # PR metrics
python econometric_model.py   # regression
```

---

## Project Structure

```
.
├── main.py                       # Pipeline orchestrator
├── policy_miner.py               # Governance document scorer
├── pr_analytics_engine.py        # PR metadata extractor
├── econometric_model.py          # OLS regression model
├── empirical_governance_data.csv # Output dataset (48 repos × 8 variables)
├── Research_Report.md            # Full findings, charts, interpretation
├── .env                          # GitHub token (not committed)
└── .gitignore
```

---

## Key Limitations

- `Rigor_Index` is keyword-density based — it counts governance language, not governance quality
- `Quality_Metric` (merge latency) is a proxy; direct quality signals (CVE counts, bug rates) weren't available
- Tier-2/3 regional language sample is small (n=149)
- 100-PR limit introduces recency bias for high-velocity repos

See [`Research_Report.md`](Research_Report.md) for full results and interpretation.

---

*Data collected May 2026 via the public GitHub API. Research context: Information Systems / IT Strategy.*
