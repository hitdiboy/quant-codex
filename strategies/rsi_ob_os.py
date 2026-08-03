"""RSI超买超卖策略
RSI &lt; 30买入，&gt; 70卖出（均值回归）。"""
from strategies._base import BaseStrategy
import pandas as _pd
import numpy as _np

class RSIOverbought(BaseStrategy):
    name = "RSI超买超卖"
    description = "RSI低于30买入，高于70卖出（均值回归）"
    period = 14
    oversold = 30
    overbought = 70
    params = {"period": (14, "RSI周期"), "oversold": (30, "超卖阈值"), "overbought": (70, "超买阈值")}

    @staticmethod
    def _rsi(s, n):
        delta = s.diff()
        gain = delta.where(delta > 0, 0).rolling(n).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(n).mean()
        rs = gain / loss.replace(0, _np.nan)
        return (100 - 100 / (1 + rs)).values

    def init(self):
        self.rsi = self.I(lambda: self._rsi(_pd.Series(self.data.Close), self.period), name="RSI")

    def next(self):
        if len(self.data) < self.period + 1:
            return
        r = self.rsi[-1]
        if r < self.oversold and not self.position:
            self.buy()
        elif r > self.overbought and self.position:
            self.position.close()
