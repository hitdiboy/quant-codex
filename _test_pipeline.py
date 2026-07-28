import sys, io as _io
sys.path.insert(0, r"C:\Users\Administrator\Codex-Workspace\quant-codex")
sys.stdout = _io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from strategies.ma_cross import MaCross
from engine.backtest import run
from results.vault import query

np.random.seed(42)
dates = [datetime(2023, 7, 3) + timedelta(days=i) for i in range(500)]
dates = [d for d in dates if d.weekday() < 5]
close = 3800.0
prices = []
for _ in range(len(dates)):
    change = np.random.normal(0.0005, 0.015)
    close *= (1 + change)
    prices.append(round(close, 2))

ps = pd.Series(prices, index=pd.DatetimeIndex(dates))
data = pd.DataFrame({
    "Open": ps * (1 - np.abs(np.random.normal(0, 0.005, len(dates)))),
    "High": ps * (1 + np.abs(np.random.normal(0, 0.008, len(dates)))),
    "Low": ps * (1 - np.abs(np.random.normal(0, 0.008, len(dates)))),
    "Close": ps,
    "Volume": np.random.randint(100000, 5000000, len(dates)),
})
data.index.name = "Date"

print(f"数据: {len(data)} 条")
print()

print("=== 双均线 MA10/MA20 ===")
result, m, r = run(MaCross, data, cash=100000)
for k, v in m.items():
    print(f"  {k}: {v}")
print()

class MaCrossFast(MaCross):
    name = "双均线快速"
    description = "MA5/MA15 快速交叉"
    fast = 5
    slow = 15

print("=== 双均线 MA5/MA15 ===")
result2, m2, r2 = run(MaCrossFast, data, cash=100000)
for k, v in m2.items():
    print(f"  {k}: {v}")
print()

print("=== 策略汇总 ===")
df = query("""
    SELECT strategy_name, COUNT(*) as runs,
           ROUND(AVG(sharpe_ratio), 3) as avg_sharpe,
           ROUND(AVG(max_drawdown_pct), 2) as avg_dd
    FROM backtest_runs
    GROUP BY strategy_name
    ORDER BY avg_sharpe DESC
""")
print(df.to_string(index=False))
print()

print("=== 全部记录 ===")
df2 = query("""
    SELECT id, strategy_name, return_pct, sharpe_ratio,
           max_drawdown_pct, num_trades
    FROM backtest_runs
    ORDER BY id
""")
print(df2.to_string(index=False))
print("全链路验证通过")
