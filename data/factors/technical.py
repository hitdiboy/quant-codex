# 技术因子计算
# 输入 OHLCV → 输出因子 DataFrame

import pandas as pd

def momentum_factors(close):
    result = pd.DataFrame(index=close.index)
    for n in [5, 10, 20, 60]:
        result[f"roc_{n}"] = close.pct_change(n)
        result[f"mom_{n}"] = close / close.shift(n) - 1
    return result

def volatility_factors(close, high, low):
    result = pd.DataFrame(index=close.index)
    for n in [5, 10, 20]:
        result[f"std_{n}"] = close.pct_change().rolling(n).std()
        result[f"atr_{n}"] = (high - low).rolling(n).mean()
    return result

def volume_factors(close, volume):
    result = pd.DataFrame(index=close.index)
    for n in [5, 10, 20]:
        result[f"vma_{n}"] = volume / volume.rolling(n).mean()
    result["obv"] = (volume * (close.diff() > 0).map({True: 1, False: -1})).cumsum()
    return result

def trend_factors(close, high, low):
    result = pd.DataFrame(index=close.index)
    for fast, slow in [(5, 20), (10, 30), (10, 60)]:
        ma_fast = close.rolling(fast).mean()
        ma_slow = close.rolling(slow).mean()
        result[f"ma_{fast}_{slow}"] = (ma_fast / ma_slow - 1) * 100
    return result

def compute_all(data):
    factors = []
    factors.append(momentum_factors(data["Close"]))
    factors.append(volatility_factors(data["Close"], data["High"], data["Low"]))
    factors.append(volume_factors(data["Close"], data["Volume"]))
    factors.append(trend_factors(data["Close"], data["High"], data["Low"]))
    result = pd.concat(factors, axis=1)
    result.index = data.index
    return result
