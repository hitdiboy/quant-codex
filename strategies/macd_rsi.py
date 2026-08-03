"""MACD + RSI组合策略
MACD金叉+RSI未超买才买入，MACD死叉+RSI未超卖才卖出。"""
from strategies._base import BaseStrategy
import pandas as _pd
import numpy as _np

class MACDRSI(BaseStrategy):
    name = "MACD+RSI组合"
    description = "MACD金叉+RSI过滤，减少假信号"
    fast = 12
    slow = 26
    signal = 9
    rsi_period = 14
    rsi_max = 70
    rsi_min = 30
    params = {"fast": (12, "MACD快线"), "slow": (26, "MACD慢线"), "signal": (9, "信号线"),
              "rsi_period": (14, "RSI周期"), "rsi_max": (70, "RSI上限"), "rsi_min": (30, "RSI下限")}

    @staticmethod
    def _rsi(s, n):
        delta = s.diff()
        gain = delta.where(delta > 0, 0).rolling(n).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(n).mean()
        rs = gain / loss.replace(0, _np.nan)
        return (100 - 100 / (1 + rs)).values

    def init(self):
        c = _pd.Series(self.data.Close)
        ef = c.ewm(span=self.fast, adjust=False).mean()
        es = c.ewm(span=self.slow, adjust=False).mean()
        macd = (ef - es).values
        sig = _pd.Series(macd).ewm(span=self.signal, adjust=False).mean().values
        hist = _pd.Series(macd) - _pd.Series(sig)
        self.macd = self.I(lambda: macd, name="MACD")
        self.sig = self.I(lambda: sig, name="Sig")
        self.hist = self.I(lambda: hist.values, name="Hist")
        self.rsi = self.I(lambda: self._rsi(c, self.rsi_period), name="RSI")

    def next(self):
        if len(self.data) < self.slow + self.signal + 2:
            return
        from backtesting.lib import crossover
        if crossover(self.macd, self.sig) and self.rsi[-1] < self.rsi_max and not self.position:
            self.buy()
        elif crossover(self.sig, self.macd) and self.rsi[-1] > self.rsi_min and self.position:
            self.position.close()
