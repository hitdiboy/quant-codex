"""ATR跟踪止损策略
入场后最高价-N倍ATR处设跟踪止损。"""
from strategies._base import BaseStrategy
import pandas as _pd
import numpy as _np

class ATRTrailing(BaseStrategy):
    name = "ATR跟踪止损"
    description = "突破MA买入，ATR跟踪止损"
    period = 20
    atr_mult = 2.0
    params = {"period": (20, "MA+ATR周期"), "atr_mult": (2.0, "ATR止损倍数")}

    def init(self):
        h, l, c = _pd.Series(self.data.High), _pd.Series(self.data.Low), _pd.Series(self.data.Close)
        tr = _np.maximum(h - l, _np.maximum(_np.abs(h - c.shift(1)), _np.abs(l - c.shift(1))))
        self.atr = self.I(lambda: tr.rolling(self.period).mean().values, name="ATR")
        self.ma = self.I(lambda: c.rolling(self.period).mean().values, name="MA")

    def next(self):
        if len(self.data) < self.period:
            return
        if self.data.Close[-1] > self.ma[-1] and not self.position:
            self.buy()
            self.stop_loss = self.data.Close[-1] - self.atr[-1] * self.atr_mult
        elif self.position:
            self.stop_loss = max(self.stop_loss, self.data.High[-1] - self.atr[-1] * self.atr_mult)
            if self.data.Close[-1] < self.stop_loss:
                self.position.close()
