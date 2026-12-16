"""Step 3b: do low-reinvestment firms (capex/D&A trough) earn higher subsequent 3y returns?
Signal date = month after the 10-K filing date (point-in-time). Return = adj. close 36 months later / adj. close at signal.
Caveat: tickers are today's listings, so firms that were delisted/acquired/bankrupt are mostly missing (survivorship bias)."""
import os, numpy as np, pandas as pd
R = os.path.join(os.path.dirname(__file__), "..")
O = f"{R}/outputs"; rng = np.random.default_rng(1)
df = pd.read_csv(f"{R}/data/panel.csv", parse_dates=["end", "filed"])
px = pd.read_csv(f"{R}/data/prices.csv", parse_dates=["month"])
px = px.drop_duplicates(["ticker", "month"], keep="last")
P = px.pivot(index="month", columns="ticker", values="adj").sort_index()
df = df[(df.capex_da > 0) & (df.capex_da < 10)].copy()
df["cq"] = df.groupby("fy").capex_da.transform(lambda s: pd.qcut(s, 5, labels=False, duplicates="drop") + 1 if len(s) >= 100 else np.nan)
df["rq"] = df.groupby("fy").roic.transform(lambda s: pd.qcut(s, 4, labels=False, duplicates="drop") + 1 if len(s) >= 100 else np.nan)
df["m0"] = (df.filed + pd.offsets.MonthBegin(2)).dt.to_period("M").dt.to_timestamp()
def fwd(r, h=36):
    t = r.ticker
    if t not in P.columns: return np.nan
    m1 = r.m0 + pd.DateOffset(months=h)
    if r.m0 not in P.index or m1 not in P.index: return np.nan
    a, b = P.at[r.m0, t], P.at[m1, t]
    return b / a - 1 if pd.notna(a) and pd.notna(b) and a > 0 else np.nan
df["ret3"] = df.apply(fwd, axis=1)
d = df.dropna(subset=["ret3", "cq"]).copy()
d["ex"] = d.ret3 - d.groupby("fy").ret3.transform("mean")   # excess vs same-year cohort average
tab = d.groupby("cq").agg(n=("ret3", "size"), ret3=("ret3", "mean"), excess=("ex", "mean"), median=("ret3", "median")).round(4)
tab.to_csv(f"{O}/returns_by_capex_quintile.csv"); print(tab)
firms = d.ticker.unique(); gb = {t: g for t, g in d.groupby("ticker")}
def spr(sel):
    x = pd.concat([gb[t] for t in sel]); return x.loc[x.cq == 1, "ex"].mean() - x.loc[x.cq == 5, "ex"].mean()
pt = spr(firms); boot = [spr(rng.choice(firms, len(firms))) for _ in range(300)]
print("Q1-Q5 excess 3y return spread", pt, np.percentile(boot, [2.5, 97.5]))
pd.DataFrame({"spread": [pt], "lo": [np.percentile(boot, 2.5)], "hi": [np.percentile(boot, 97.5)], "n_obs": [len(d)], "n_firms": [len(firms)]}).to_csv(f"{O}/returns_spread.csv", index=False)
r = d.dropna(subset=["rq"]).groupby("rq").agg(n=("ret3", "size"), ret3=("ret3", "mean"), excess=("ex", "mean")).round(4)
r.to_csv(f"{O}/returns_by_roic_quartile.csv"); print(r)
