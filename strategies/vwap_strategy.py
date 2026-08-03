"""VWAP成交量加权均价策略
价格在VWAP之上做多，之下做空。"""
from strategies._base import BaseStrategy
import pandas as _pd
import numpy as _np

class VWAPStrategy(BaseStrategy):
    name = "VWAP策略"
    description = "价格在VWAP之上买入，之下卖出"
    period = 20
    params = {"period": (20, "VWAP周期")}

    def init(self):
        h, l, c, v = self.data.High, self.data.Low, self.data.Close, self.data.Volume
        tp = (h + l + c) / 3
        vwap = (_pd.Series(tp * v).rolling(self.period).sum() / _pd.Series(v).rolling(self.period).sum()).values
        self.vwap = self.I(lambda: vwap, name="VWAP")

    def next(self):
        if len(self.data) < self.period + 1:
            return
        if self.data.Close[-1] > self.vwap[-1] and not self.position:
            self.buy()
        elif self.data.Close[-1] < self.vwap[-1] and self.position:
            self.position.close()
