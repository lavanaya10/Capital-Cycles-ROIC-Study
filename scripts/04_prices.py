"""Step 4: monthly adjusted prices (Yahoo Finance chart API) for tickers present in the panel.
Delisted / renamed tickers return nothing -> survivorship bias in the return test, which the write-up discloses."""
import os, json, time, requests
import pandas as pd
from concurrent.futures import ThreadPoolExecutor

R = os.path.join(os.path.dirname(__file__), "..")
panel = pd.read_csv(f"{R}/data/panel.csv")
tickers = sorted(panel.ticker.dropna().unique())
os.makedirs(f"{R}/data/px", exist_ok=True)

def one(t):
    p = f"{R}/data/px/{t}.json"
    if os.path.exists(p): return
    for i in range(3):
        try:
            r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?range=20y&interval=1mo&events=div,splits",
                             headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
            if r.status_code == 200:
                res = r.json()["chart"]["result"]
                if res and "timestamp" in res[0]:
                    x = res[0]; adj = x["indicators"].get("adjclose", [{}])[0].get("adjclose")
                    json.dump({"ts": x["timestamp"], "adj": adj}, open(p, "w"))
                else: json.dump({"ts": [], "adj": []}, open(p, "w"))
                return
            if r.status_code == 404:
                json.dump({"ts": [], "adj": []}, open(p, "w")); return
            time.sleep(3 * (i + 1))
        except Exception: time.sleep(2)

with ThreadPoolExecutor(6) as ex:
    for n, _ in enumerate(ex.map(one, tickers)):
        if n % 100 == 0: print(n, len(tickers), flush=True)
rows = []
for t in tickers:
    p = f"{R}/data/px/{t}.json"
    if not os.path.exists(p): continue
    d = json.load(open(p))
    if not d["ts"] or not d["adj"]: continue
    for ts, a in zip(d["ts"], d["adj"]):
        if a: rows.append((t, pd.Timestamp(ts, unit="s").to_period("M").to_timestamp(), a))
pd.DataFrame(rows, columns=["ticker", "month", "adj"]).to_csv(f"{R}/data/prices.csv", index=False)
print("prices for", len({r[0] for r in rows}), "of", len(tickers), "tickers")
