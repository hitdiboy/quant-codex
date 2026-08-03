"""KDJ随机指标策略
A股最常用短线指标之一。"""
from strategies._base import BaseStrategy
import pandas as _pd
import numpy as _np

class KDJStrategy(BaseStrategy):
    name = "KDJ策略"
    description = "K上穿D买入，K下穿D卖出"
    period = 9
    k_smooth = 3
    d_smooth = 3
    params = {"period": (9, "RSV周期"), "k_smooth": (3, "K平滑"), "d_smooth": (3, "D平滑")}

    def init(self):
        hh = _pd.Series(self.data.High).rolling(self.period).max()
        ll = _pd.Series(self.data.Low).rolling(self.period).min()
        rsv = ((self.data.Close - ll) / (hh - ll).replace(0, _np.nan) * 100).values
        k = _pd.Series(rsv).ewm(alpha=1/self.k_smooth, adjust=False).mean().values
        d = _pd.Series(k).ewm(alpha=1/self.d_smooth, adjust=False).mean().values
        self.k_line = self.I(lambda: k, name="K")
        self.d_line = self.I(lambda: d, name="D")

    def next(self):
        from backtesting.lib import crossover
        if len(self.data) < self.period + self.k_smooth + 2:
            return
        if crossover(self.k_line, self.d_line):
            self.buy()
        elif crossover(self.d_line, self.k_line):
            self.sell()
