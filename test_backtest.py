import sys, io
sys.path.insert(0, r"C:\Users\Administrator\Codex-Workspace\quant-codex")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

from strategies.ma_cross import MaCross
from engine.backtest import run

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

print(f"数据: {len(data)} 条, {data.index[0].date()} → {data.index[-1].date()}")
print(f"收盘: {data.Close.iloc[0]:.2f} → {data.Close.iloc[-1]:.2f}")
print()

result, metrics, risk = run(MaCross, data, cash=100000)

print("=== 双均线回测结果 ===")
for k, v in metrics.items():
    print(f"  {k}: {v}")
print()

print("=== 风控 ===")
for k, v in risk.items():
    if v:
        for w in v:
            print(f"  ⚠ {k}: {w}")
    else:
        print(f"  ✓ {k}: 通过")
print()

print(f"交易次数: {result['# Trades']}")
print(f"最终权益: ¥{result['Equity Final [¥]']:.2f}")
print(f"总收益率: {result['Return [%]']:.2f}%")
