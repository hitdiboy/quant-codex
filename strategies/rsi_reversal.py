"""RSI 均值回归策略

逻辑：RSI超卖(<30)买入，RSI超买(>70)卖出。
"""

from strategies._base import BaseStrategy
import pandas as _pd


class RsiReversal(BaseStrategy):
    name = "RSI均值回归"
    description = "RSI<30 买入 / RSI>70 卖出，均值回归逻辑"

    period = 14
    overbought = 70
    oversold = 30

    params = {
        "period": (14, "RSI周期"),
        "overbought": (70, "超买阈值"),
        "oversold": (30, "超卖阈值"),
    }

    def init(self):
        close = self.data.Close
        self.rsi = self.I(lambda x: self._calc_rsi(x, self.period).values,
                          close, name="RSI")

    @staticmethod
    def _calc_rsi(prices, n):
        diff = _pd.Series(prices).diff()
        gain = diff.clip(lower=0).rolling(n).mean()
        loss = (-diff).clip(lower=0).rolling(n).mean()
        rs = gain / loss.replace(0, float('nan'))
        return 100 - (100 / (1 + rs))

    def next(self):
        if len(self.data) < self.period + 1:
            return
        if self.rsi[-1] < self.oversold and not self.position:
            self.buy()
        elif self.rsi[-1] > self.overbought and self.position:
            self.position.close()
