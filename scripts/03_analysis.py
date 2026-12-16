"""Step 3: ROIC persistence + capital-cycle tests on the firm-year panel."""
import os, numpy as np, pandas as pd
from scipy import stats
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = os.path.join(os.path.dirname(__file__), "..", "data")
O = os.path.join(os.path.dirname(__file__), "..", "outputs")
rng = np.random.default_rng(0)
df = pd.read_csv(f"{D}/panel.csv", parse_dates=["end", "filed"])
res = {}

def wilson(k, n, z=1.96):
    if n == 0: return (np.nan, np.nan)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h

# ---------- A. ROIC persistence ----------
df["q"] = df.groupby("fy").roic.transform(lambda s: pd.qcut(s, 4, labels=False, duplicates="drop") + 1 if len(s) >= 80 else np.nan)
lines = []
for k in (1, 3, 5, 8):
    m = df[["cik", "fy", "q", "roic"]].merge(
        df[["cik", "fy", "q", "roic"]].assign(fy=lambda x: x.fy - k), on=["cik", "fy"], suffixes=("", f"_f"))
    m = m.dropna(subset=["q", "q_f"])
    top = m[m.q == 4]; bot = m[m.q == 1]
    t_t = int((top.q_f == 4).sum()); b_t = int((bot.q_f == 4).sum())
    rho = stats.spearmanr(m.roic, m.roic_f).statistic
    lines.append(dict(horizon_yrs=k, n_pairs=len(m),
                      top_stays_top=t_t / max(len(top), 1), top_ci_lo=float(wilson(t_t, len(top))[0]), top_ci_hi=float(wilson(t_t, len(top))[1]),
                      bottom_becomes_top=b_t / max(len(bot), 1), bot_ci_lo=float(wilson(b_t, len(bot))[0]), bot_ci_hi=float(wilson(b_t, len(bot))[1]),
                      top_falls_to_bottom_half=float((top.q_f <= 2).mean()),
                      rank_corr=rho))
A = pd.DataFrame(lines); A.to_csv(f"{O}/roic_persistence.csv", index=False)
print(A.to_string())

# transition matrix at 5y
m5 = df[["cik", "fy", "q"]].merge(df[["cik", "fy", "q"]].assign(fy=lambda x: x.fy - 5), on=["cik", "fy"], suffixes=("", "_f")).dropna()
T = pd.crosstab(m5.q, m5.q_f, normalize="index").round(3); T.to_csv(f"{O}/transition_5y.csv"); print(T)

# ---------- B. Capital cycle ----------
df = df.sort_values(["cik", "fy"])
for h in (3,):
    for col in ("op_margin", "roic"):
        df[f"d_{col}_{h}"] = df.groupby("cik")[col].shift(-h) - df[col]
        ok = df.groupby("cik").fy.shift(-h) - df.fy == h
        df.loc[~ok, f"d_{col}_{h}"] = np.nan
d = df[(df.capex_da > 0) & (df.capex_da < 10)].copy()
d["cq"] = d.groupby("fy").capex_da.transform(lambda s: pd.qcut(s, 5, labels=False, duplicates="drop") + 1 if len(s) >= 100 else np.nan)
B = d.dropna(subset=["cq"]).groupby("cq").agg(n=("cik", "size"), capex_da=("capex_da", "median"),
        d_margin_3y=("d_op_margin_3", "mean"), d_roic_3y=("d_roic_3", "mean")).round(4)
# bootstrap CI of Q1-Q5 spread, resampling firms
firms = d.cik.unique(); gb = {c: g for c, g in d.dropna(subset=["cq"]).groupby("cik")}
def spread(sel, col):
    x = pd.concat([gb[c] for c in sel if c in gb])
    return x.loc[x.cq == 1, col].mean() - x.loc[x.cq == 5, col].mean()
bs = {}
for col in ("d_op_margin_3", "d_roic_3"):
    pt = spread(firms, col)
    boot = [spread(rng.choice(firms, len(firms)), col) for _ in range(300)]
    bs[col] = (pt, np.nanpercentile(boot, 2.5), np.nanpercentile(boot, 97.5))
B.to_csv(f"{O}/capex_quintiles.csv"); print(B); print(bs)
pd.DataFrame(bs, index=["spread_Q1_minus_Q5", "ci_lo", "ci_hi"]).T.to_csv(f"{O}/capex_spread.csv")

# industry-level: aggregate capex/D&A by SIC3-year, trough vs rest
ind = df.groupby(["sic3", "fy"]).agg(n=("cik", "size"), capex=("capex", "sum"), da=("da", "sum"),
        margin=("op_margin", "median"), roic=("roic", "median")).reset_index()
ind = ind[ind.n >= 5]; ind["cd"] = ind.capex / ind.da
ind = ind.sort_values(["sic3", "fy"])
for col in ("margin", "roic"):
    ind[f"f_{col}"] = ind.groupby("sic3")[col].shift(-3) - ind[col]
    ok = ind.groupby("sic3").fy.shift(-3) - ind.fy == 3
    ind.loc[~ok, f"f_{col}"] = np.nan
ind["trough"] = ind.cd <= ind.cd.quantile(.2)
I = ind.dropna(subset=["f_margin"]).groupby("trough").agg(n=("sic3", "size"), f_margin=("f_margin", "mean"), f_roic=("f_roic", "mean")).round(4)
I.to_csv(f"{O}/industry_trough.csv"); print(I)

# ---------- figures ----------
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].bar(A.horizon_yrs.astype(str), A.top_stays_top, color="#1B365D", label="Top quartile -> top quartile")
ax[0].bar(A.horizon_yrs.astype(str), A.bottom_becomes_top, color="#9AA9BF", width=.4, label="Bottom quartile -> top quartile")
ax[0].axhline(.25, ls="--", c="grey"); ax[0].set_title("ROIC persistence by horizon"); ax[0].set_xlabel("years ahead"); ax[0].legend(fontsize=7)
ax[1].bar(B.index.astype(int).astype(str), B.d_margin_3y * 100, color="#1B365D")
ax[1].set_title("3y change in op. margin (pp) by capex/D&A quintile"); ax[1].set_xlabel("1 = lowest reinvestment")
plt.tight_layout(); plt.savefig(f"{O}/summary.png", dpi=160)
