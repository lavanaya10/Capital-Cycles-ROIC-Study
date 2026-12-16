"""Step 1: build universe of US-listed industrial / materials / energy filers from SEC EDGAR
and download their XBRL company facts. Respects SEC fair access (<=8 req/s, declared User-Agent).
Resumable: skips files already on disk."""
import json, os, time, sys, requests
from concurrent.futures import ThreadPoolExecutor

UA = {"User-Agent": "Lavanaya Singh lavanaya24@iitk.ac.in (academic research)"}
D = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(f"{D}/subs", exist_ok=True); os.makedirs(f"{D}/facts", exist_ok=True)

import threading
_last = [0.0]; _lock = threading.Lock()
def get(url, tries=4):
    for i in range(tries):
        with _lock:
            dt = time.time() - _last[0]
            if dt < 0.13: time.sleep(0.13 - dt)
            _last[0] = time.time()
        try:
            r = requests.get(url, headers=UA, timeout=30)
            if r.status_code == 200: return r
            if r.status_code in (403, 429): time.sleep(5 * (i + 1))
            elif r.status_code == 404: return None
        except requests.RequestException:
            time.sleep(2)
    return None

# SIC ranges: mining/oil&gas, construction, manufacturing (chem, metals, machinery, transport equip), utilities excluded
def in_scope(sic):
    return sic and (1000 <= sic <= 1499 or 1500 <= sic <= 1799 or 2800 <= sic <= 3999 or 4400 <= sic <= 4799 and False)

def main():
    r = get("https://www.sec.gov/files/company_tickers.json")
    tick = r.json()
    rows = list(tick.values())
    print("tickers", len(rows)); sys.stdout.flush()
    cik_of = {}
    for x in rows:
        cik_of.setdefault(x["cik_str"], x["ticker"])
    ciks = sorted(cik_of)
    # submissions -> SIC
    sic = {}
    def sub(c):
        p = f"{D}/subs/{c}.json"
        if os.path.exists(p): return json.load(open(p))
        r = get(f"https://data.sec.gov/submissions/CIK{c:010d}.json")
        if r is None: return None
        j = r.json()
        meta = {"cik": c, "ticker": cik_of[c], "name": j.get("name"), "sic": int(j["sic"]) if j.get("sic") else None,
                "sicDescription": j.get("sicDescription"), "exchanges": j.get("exchanges")}
        json.dump(meta, open(p, "w")); return meta
    with ThreadPoolExecutor(8) as ex:
        for n, m in enumerate(ex.map(sub, ciks)):
            if m: sic[m["cik"]] = m
            if n % 500 == 0: print("subs", n, len(ciks)); sys.stdout.flush()
    scope = [m for m in sic.values() if in_scope(m["sic"]) and m.get("exchanges")]
    print("in scope", len(scope)); sys.stdout.flush()
    json.dump(scope, open(f"{D}/universe.json", "w"))
    def fac(m):
        p = f"{D}/facts/{m['cik']}.json"
        if os.path.exists(p): return
        r = get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{m['cik']:010d}.json")
        if r is not None: open(p, "wb").write(r.content)
    with ThreadPoolExecutor(8) as ex:
        for n, _ in enumerate(ex.map(fac, scope)):
            if n % 100 == 0: print("facts", n, len(scope)); sys.stdout.flush()
    print("DONE")

if __name__ == "__main__":
    main()
