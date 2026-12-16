"""Step 2: turn raw XBRL company facts into an annual firm-year panel.
ROIC = EBIT*(1-21%) / average invested capital, IC = equity + debt - cash.
Only values taken from 10-K filings; the value used for each fiscal year is the one first filed
(filing date kept so every observation is point-in-time)."""
import json, os, glob
import pandas as pd, numpy as np

D = os.path.join(os.path.dirname(__file__), "..", "data")
TAX = 0.21
USD = "USD"

TAGS = {
    "opinc":  ["OperatingIncomeLoss"],
    "rev":    ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet",
               "RevenueFromContractWithCustomerIncludingAssessedTax"],
    "equity": ["StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "StockholdersEquity"],
    "debt_lt":["LongTermDebt", "LongTermDebtNoncurrent"],
    "debt_st":["LongTermDebtCurrent", "DebtCurrent", "ShortTermBorrowings"],
    "cash":   ["CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"],
    "capex":  ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"],
    "da":     ["DepreciationDepletionAndAmortization", "DepreciationAndAmortization",
               "DepreciationAmortizationAndAccretionNet", "Depreciation"],
    "cfo":    ["NetCashProvidedByUsedInOperatingActivities"],
    "ni":     ["NetIncomeLoss"],
}
FLOW = {"opinc", "rev", "capex", "da", "cfo", "ni"}

def series(facts, tags, flow):
    """first-available tag priority, one value per fiscal-year end, earliest filing (point in time)"""
    out = {}
    gaap = facts.get("facts", {}).get("us-gaap", {})
    for tag in tags:
        if tag not in gaap: continue
        got = {}
        for u in gaap[tag]["units"].get(USD, []):
            if not str(u.get("form", "")).startswith("10-K"): continue
            end = pd.Timestamp(u["end"])
            if flow:
                if "start" not in u: continue
                days = (end - pd.Timestamp(u["start"])).days
                if not 350 <= days <= 380: continue
            key = end
            filed = pd.Timestamp(u["filed"])
            if key not in got or filed < got[key][1]:
                got[key] = (u["val"], filed)
        for k, v in got.items():          # lower-priority tags only fill years the higher ones lack
            if not any(abs((k - e).days) < 20 for e in out): out[k] = v
    return out

def build():
    uni = {m["cik"]: m for m in json.load(open(f"{D}/universe.json"))}
    rows = []
    for p in glob.glob(f"{D}/facts/*.json"):
        cik = int(os.path.basename(p)[:-5])
        try: f = json.load(open(p))
        except Exception: continue
        S = {k: series(f, v, k in FLOW) for k, v in TAGS.items()}
        ends = set()
        for k in ("opinc", "equity", "rev"):
            ends |= set(S[k])
        for e in sorted(ends):
            def g(k):
                return S[k][e][0] if e in S[k] else np.nan
            filed = max([S[k][e][1] for k in S if e in S[k]], default=pd.NaT)
            rows.append(dict(cik=cik, ticker=uni[cik]["ticker"], name=uni[cik]["name"], sic=uni[cik]["sic"],
                             end=e, filed=filed, opinc=g("opinc"), rev=g("rev"), equity=g("equity"),
                             debt_lt=g("debt_lt"), debt_st=g("debt_st"), cash=g("cash"),
                             capex=g("capex"), da=g("da"), cfo=g("cfo"), ni=g("ni")))
    df = pd.DataFrame(rows)
    df["fy"] = np.where(df.end.dt.month <= 3, df.end.dt.year - 1, df.end.dt.year)
    df = df.sort_values(["cik", "end"]).drop_duplicates(["cik", "fy"], keep="last")
    df["debt"] = df.debt_lt.fillna(0) + df.debt_st.fillna(0)
    df["ic"] = df.equity + df.debt - df.cash.fillna(0)
    df = df.sort_values(["cik", "fy"])
    df["ic_prev"] = df.groupby("cik").ic.shift(1)
    prev_fy = df.groupby("cik").fy.shift(1)
    df.loc[df.fy - prev_fy != 1, "ic_prev"] = np.nan
    df["avg_ic"] = (df.ic + df.ic_prev) / 2
    df["roic"] = df.opinc * (1 - TAX) / df.avg_ic
    df["op_margin"] = df.opinc / df.rev
    df["capex_da"] = df.capex / df.da
    df["fcf"] = df.cfo - df.capex
    df["fcf_conv"] = df.fcf / df.ni.where(df.ni > 0)
    df["sic3"] = df.sic // 10
    # quality filters
    df = df[(df.fy >= 2010) & (df.fy <= 2025)]
    ok = (df.rev >= 1e8) & (df.avg_ic >= 5e7) & df.roic.notna()
    df = df[ok].copy()
    df["roic"] = df.roic.clip(df.roic.quantile(.01), df.roic.quantile(.99))
    df.to_csv(f"{D}/panel.csv", index=False)
    print(len(df), "firm-years;", df.cik.nunique(), "firms")
    print(df.groupby("fy").size().to_string())
    return df

if __name__ == "__main__":
    build()
