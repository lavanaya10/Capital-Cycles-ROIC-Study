# Capital Cycles & ROIC Persistence: 10-Year Empirical Study

An empirical test of **ROIC durability** and the **capital-cycle hypothesis** across **860 US-listed industrial, materials, and energy companies** (**8,775 firm-years**, FY2010–FY2025), built directly from SEC EDGAR XBRL 10-K filings.

---

## Core Questions

1. **How durable are high returns on invested capital?** When a capital-intensive business earns top-quartile ROIC, how often does it sustain that moat 3, 5, and 8 years later?
2. **Does capital scarcity drive subsequent fundamental recovery?** Do firms and industries at CapEx-to-Depreciation troughs experience superior operating-margin expansion, ROIC recovery, and 3-year forward stock returns?

![ROIC Persistence and Capital-Cycle Margin Expansion](outputs/summary.png)

---

## Dataset & Methodology

* **Universe:** 860 US-listed filers in SIC 1000–1799 and 2800–3999 (mining, oil & gas, construction, chemicals, metals, machinery, transport equipment), filtered to revenue $\ge$ \$100M and average invested capital $\ge$ \$50M (8,775 firm-years, FY2010–FY2025).
* **Point-in-time accounting:** Only annual 10-K filings are used, taking the **earliest-filed** value per fiscal year (ignoring subsequent restatements) so signals rely strictly on information available on each filing date.
* **Definitions:**
  * $\text{ROIC} = \text{Operating Income} \times (1 - 21\%) / \text{Average Invested Capital}$, where $\text{Invested Capital} = \text{Equity} + \text{Debt} - \text{Cash}$ (winsorized at 1st/99th percentiles).
  * $\text{Reinvestment Ratio} = \text{CapEx} / \text{D\&A}$, ranked into within-year quintiles.
  * **Forward returns:** Monthly adjusted closes from Yahoo Finance (859 of 860 tickers), measured over 36 months starting two months after each 10-K filing date.

---

## Key Findings

### 1. ROIC Persists, But Decays Materially Over Time

Top-quartile ROIC firms remain in the top quartile far above the 25% random baseline, yet more than half eventually fall out by year 5:

| Horizon | Firm-Year Pairs | Top Quartile Stays Top (95% CI) | Bottom Quartile Reaches Top (95% CI) | Top Falls to Bottom Half | Rank Correlation ($\rho$) |
|---:|---:|---:|---:|---:|---:|
| 1 year | 7,740 | **70.5%** (68.4–72.5%) | 5.4% (4.5–6.5%) | 10.9% | 0.730 |
| 3 years | 6,162 | **52.0%** (49.5–54.4%) | 12.3% (10.7–14.1%) | 23.5% | 0.465 |
| 5 years | 4,833 | **48.5%** (45.7–51.3%) | 14.9% (13.0–17.1%) | 26.0% | 0.383 |
| 8 years | 3,121 | **43.1%** (39.8–46.6%) | 20.2% (17.5–23.3%) | 28.6% | 0.266 |

Full 5-year transition matrix available in [outputs/transition_5y.csv](outputs/transition_5y.csv).

### 2. Low Reinvestment Strongly Precedes Fundamental Margin & ROIC Recovery

Across 3-year forward windows, firms in the lowest CapEx/D&A quintile expand operating margins and ROIC while heavy spenders suffer sharp deterioration:

| CapEx / D&A Quintile | Obs | Median CapEx / D&A | 3y $\Delta$ Operating Margin | 3y $\Delta$ ROIC |
|---:|---:|---:|---:|---:|
| **Q1 (Lowest Reinvestment)** | 1,640 | 0.33× | **+1.84 pp** | **+1.28 pp** |
| Q2 | 1,629 | 0.61× | +0.93 pp | +0.87 pp |
| Q3 | 1,632 | 0.88× | -0.99 pp | -1.65 pp |
| Q4 | 1,629 | 1.19× | -1.54 pp | -3.83 pp |
| **Q5 (Highest Reinvestment)** | 1,636 | 2.01× | **-3.73 pp** | **-5.80 pp** |
| **Spread (Q1 − Q5, Firm-Clustered Bootstrap 95% CI)** | — | — | **+5.57 pp (2.01 to 9.80)** | **+7.07 pp (4.51 to 9.32)** |

* **Industry-level capital cycles (3-digit SIC, $\ge$ 5 firms):** Industry-years in the lowest quintile of aggregate CapEx/D&A ($n = 78$) saw **+2.70 pp** 3-year median operating-margin expansion and **+1.35 pp** ROIC expansion, vs. **-1.16 pp** and **-1.61 pp** across all other industry-years ($n = 290$). See [outputs/industry_trough.csv](outputs/industry_trough.csv).

### 3. Forward Stock Returns: No Statistically Reliable Mechanical Edge

| CapEx / D&A Quintile | Obs | Mean 3y Return | Mean 3y Excess Return (vs. Cohort) | Median 3y Return |
|---:|---:|---:|---:|---:|
| Q1 (Lowest Reinvestment) | 1,186 | +67.5% | +10.1% | +33.0% |
| Q2 | 1,183 | +52.6% | -5.2% | +33.2% |
| Q3 | 1,202 | +60.2% | +2.4% | +36.2% |
| Q4 | 1,204 | +54.3% | -4.0% | +33.1% |
| Q5 (Highest Reinvestment) | 1,171 | +53.9% | -3.4% | +15.5% |

* **Q1 − Q5 excess 3-year return spread:** **+13.5 pp**, with a firm-clustered bootstrap 95% CI of **-11.1 pp to +40.3 pp** (5,946 observations across 704 firms) — **not statistically distinguishable from zero**.
* **ROIC quartile returns:** Bottom-quartile ROIC firms earned **+14.3%** 3-year excess returns vs. **-11.9%** for top-quartile ROIC firms ([outputs/returns_by_roic_quartile.csv](outputs/returns_by_roic_quartile.csv)), underscoring that high quality alone does not overcome starting valuation or cyclical mean reversion.

---

## Limitations & Methodological Caveats

* **Survivorship bias:** The ticker universe is sourced from current SEC listings; delisted, acquired, and bankrupt firms are largely absent. This biases average forward returns upward and likely overstates ROIC persistence.
* **Mean reversion confounding:** Low CapEx/D&A often coincides with depressed trough margins that partially mean-revert independently of industry supply discipline.
* **Accounting simplifications:** Uses a flat 21% statutory tax rate, unadjusted GAAP operating income (including impairments), and standard balance-sheet invested capital without goodwill or operating-lease adjustments.
* **Inference caveats:** Overlapping 3-year windows; bootstrap resamples firms (accounting for within-firm serial correlation) but not cross-sectional macro year effects. Returns are equal-weighted cohort-excess, not factor-risk-adjusted. XBRL tag coverage is thinner prior to 2016.

---

## Repository Structure & Reproduction

```
├── outputs/
│   ├── summary.png                       # Persistence & capital-cycle summary chart
│   ├── roic_persistence.csv              # Horizon persistence & Wilson 95% CIs
│   ├── transition_5y.csv                 # 5-year ROIC quartile transition matrix
│   ├── capex_quintiles.csv               # 3y margin & ROIC deltas by CapEx/D&A quintile
│   ├── capex_spread.csv                  # Q1 - Q5 firm-clustered bootstrap CIs
│   ├── industry_trough.csv               # 3-digit SIC industry trough vs. non-trough
│   ├── returns_by_capex_quintile.csv     # 3y point-in-time forward returns by CapEx/D&A
│   ├── returns_by_roic_quartile.csv      # 3y forward returns by ROIC quartile
│   └── returns_spread.csv                # Q1 - Q5 excess return spread & bootstrap CI
├── scripts/
│   ├── 01_fetch_edgar.py                 # Rate-limited SEC EDGAR XBRL fetcher
│   ├── 02_build_panel.py                 # Earliest-filed 10-K firm-year panel builder
│   ├── 03_analysis.py                    # ROIC persistence & capital-cycle tests
│   ├── 04_prices.py                      # Yahoo Finance monthly adjusted-close fetcher
│   └── 03b_returns.py                    # Point-in-time 3-year forward return test
└── requirements.txt
```

```bash
pip install -r requirements.txt
python scripts/01_fetch_edgar.py
python scripts/02_build_panel.py
python scripts/03_analysis.py
python scripts/04_prices.py
python scripts/03b_returns.py
```

*(Note: SEC EDGAR fair-access policy requires a valid contact string in the `User-Agent` header of `scripts/01_fetch_edgar.py`.)*
