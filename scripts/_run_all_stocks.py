# -*- coding: utf-8 -*-
"""鍏ㄩ噺鍥炴祴锛氳窇鎵€鏈変腑灏忔澘+绉戝垱鏉?""
import sys, os, time, pandas as pd, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), os.pardir))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), os.pardir, "strategies"))
from backtesting import Backtest
from strategies.custom.strategy_001_dragon_first_yin import DragonFirstYin

CACHE = os.path.join(os.path.dirname(__file__), os.pardir, "data", "cache")

idx_path = os.path.join(CACHE, "_index_csi300.parquet")
idx_date_map = {}
if os.path.exists(idx_path):
    idx = pd.read_parquet(idx_path)
    idx.columns = [c[0] if isinstance(c, tuple) else c for c in idx.columns]
    rename_idx = {c: "idx_close" for c in idx.columns if c.strip().lower() == "close"}
    idx = idx.rename(columns=rename_idx)
    if "trade_date" in idx.columns:
        idx["trade_date"] = pd.to_datetime(idx["trade_date"])
        idx = idx.set_index("trade_date")
    if "idx_close" in idx.columns:
        idx = idx[["idx_close"]].dropna().sort_index()
        idx["ma60"] = idx["idx_close"].rolling(60).mean()
        idx["above"] = idx["idx_close"] > idx["ma60"]
        idx_date_map = dict(zip(idx.index.date, idx["above"]))

files = sorted([f.replace(".parquet","") for f in os.listdir(CACHE)
         if f.endswith(".parquet") and not f.startswith("_")
         and f[:3] in ("688","002")])

board_data = {"绉戝垱鏉?:[],"涓皬鏉?:[]}
total_signal = 0
start_ts = time.time()
total = len(files)

print(f"鍏ㄩ噺鍥炴祴寮€濮嬶細{total}鍙偂绁紙涓皬鏉?绉戝垱鏉匡級")
print("=" * 90)

for idx, code in enumerate(files):
    path = os.path.join(CACHE, f"{code}.parquet")
    try:
        df = pd.read_parquet(path)
        rename = {}
        for c in df.columns:
            cl = c.strip().lower()
            if cl in ("open","open_p"): rename[c]="Open"
            elif cl in ("high","high_p"): rename[c]="High"
            elif cl in ("low","low_p"): rename[c]="Low"
            elif cl in ("close","close_p"): rename[c]="Close"
            elif cl in ("volume","vol"): rename[c]="Volume"
        df = df.rename(columns=rename)
        if "trade_date" in df.columns:
            df["trade_date"] = pd.to_datetime(df["trade_date"])
            df = df.set_index("trade_date")
        cols = [c for c in ("Open","High","Low","Close","Volume") if c in df.columns]
        if len(cols) < 5: continue
        df = df[cols].dropna().sort_index()
        df.index.name = "Date"
        if len(df) < 200: continue

        if idx_date_map:
            df["market_above_ma60"] = 1.0
            for d in df.index:
                dd = d.date()
                if dd in idx_date_map:
                    df.at[d, "market_above_ma60"] = 1.0 if idx_date_map[dd] else 0.0
        else:
            df["market_above_ma60"] = 1.0

        board = DragonFirstYin.classify_board(code)
        Strat = type("Full", (DragonFirstYin,), {"stock_code": code})
        bt = Backtest(df, Strat, cash=100000, commission=0.0003)
        res = bt.run()

        if res["# Trades"] > 0:
            total_signal += 1
            board_data[board].append({
                "code": code,
                "trades": res["# Trades"],
                "ret": res["Return [%]"],
                "sharpe": res.get("Sharpe Ratio", 0),
                "wr": res.get("Win Rate [%]", 0),
            })
    except:
        pass

    if (idx + 1) % 100 == 0 or idx == total - 1:
        pct = (idx+1)/total*100
        elapsed = time.time() - start_ts
        print(f"  {idx+1}/{total} ({pct:.0f}%) signal={total_signal} {elapsed:.0f}s")

elapsed = round(time.time() - start_ts, 1)
print()
print("=" * 90)
print("鍏ㄩ噺鍥炴祴缁撴灉锛坴13: 鏀?绉诲姩姝㈡崯 鈥?2澶╂寔浠?绉诲姩姝㈡崯3.5%+鍒嗘壒姝㈢泩5%锛?)
print("=" * 90)
print(f"鎬绘牱鏈? {total}鍙? 鏈変俊鍙? {total_signal}鍙?)
print()

for board in ["绉戝垱鏉?,"涓皬鏉?]:
    prefix = "688" if board == "绉戝垱鏉? else "002"
    records = board_data[board]
    n = sum(1 for c in files if c[:3] == prefix)
    if not records:
        print(f"{board}: {n}鍙? 淇″彿=0")
        continue
    rets = [r["ret"] for r in records]
    positive = sum(1 for r in rets if r > 0)
    avg_ret = np.mean(rets)
    med_ret = np.median(rets)
    shp = [r["sharpe"] for r in records if not np.isnan(r["sharpe"])]
    avg_shp = np.mean(shp) if shp else 0
    wr_vals = [r["wr"] for r in records if not np.isnan(r["wr"])]
    avg_wr = np.mean(wr_vals) if wr_vals else 0

    neg = sum(1 for r in rets if r < 0)
    zero = sum(1 for r in rets if r == 0)

    print(f"{board}: {n}鍙? 淇″彿={len(records)}, 姝?{positive}, 璐?{neg}, 骞?{zero}")
    print(f"      姝ｅ崰姣?{positive/len(records)*100:.1f}%, 鑳滅巼={avg_wr:.1f}%, 骞冲潎鏀剁泭={avg_ret:.2f}%, 涓綅鏀剁泭={med_ret:.2f}%, 澶忔櫘={avg_shp:.3f}")

    top5 = sorted(records, key=lambda r: r["ret"], reverse=True)[:5]
    codes = ", ".join(f'{r["code"]}(+{r["ret"]:.1f}%)' for r in top5)
    print(f"      鍓?: {codes}")

print()
print(f"鑰楁椂: {elapsed}s")
print("瀹屾垚")
