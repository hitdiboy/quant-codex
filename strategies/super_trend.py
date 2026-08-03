"""超级趋势策略
ATR-based SuperTrend，A股主流趋势跟踪。"""
from strategies._base import BaseStrategy
import pandas as _pd
import numpy as _np

class SuperTrend(BaseStrategy):
    name = "超级趋势"
    description = "ATR上下轨通道，突破方向跟踪"
    period = 10
    multiplier = 3.0
    params = {"period": (10, "ATR周期"), "multiplier": (3.0, "ATR倍数")}

    def init(self):
        h, l, c = _pd.Series(self.data.High), _pd.Series(self.data.Low), _pd.Series(self.data.Close)
        tr = _np.maximum(h - l, _np.maximum(_np.abs(h - c.shift(1)), _np.abs(l - c.shift(1))))
        atr = tr.rolling(self.period).mean().values
        hl_avg = ((h + l) / 2).values
        self.upper = self.I(lambda: hl_avg + self.multiplier * atr, name="ST_U")
        self.lower = self.I(lambda: hl_avg - self.multiplier * atr, name="ST_L")
        self.trend = 1

    def next(self):
        if len(self.data) < self.period:
            return
        if self.data.Close[-1] > self.upper[-1]:
            self.trend = 1
        elif self.data.Close[-1] < self.lower[-1]:
            self.trend = -1
        if self.trend == 1 and not self.position:
            self.buy()
        elif self.trend == -1 and self.position:
            self.position.close()
