"""唐奇安通道突破
N日最高/最低通道突破。"""
from strategies._base import BaseStrategy
import pandas as _pd

class DonchianBreakout(BaseStrategy):
    name = "唐奇安突破"
    description = "突破N日最高买入，跌破N日最低卖出"
    period = 20
    params = {"period": (20, "通道周期")}

    def init(self):
        self.dc_high = self.I(
            lambda: _pd.Series(self.data.High).rolling(self.period).max().values, name="DC_H")
        self.dc_low = self.I(
            lambda: _pd.Series(self.data.Low).rolling(self.period).min().values, name="DC_L")

    def next(self):
        if len(self.data) < self.period + 1:
            return
        if self.data.Close[-1] > self.dc_high[-2] and not self.position:
            self.buy()
        elif self.data.Close[-1] < self.dc_low[-2] and self.position:
            self.position.close()
