"""价格通道策略
N日最高/最低通道内低买高卖。"""
from strategies._base import BaseStrategy
import pandas as _pd

class PriceChannel(BaseStrategy):
    name = "价格通道"
    description = "在N日高低通道内做均值回归"
    period = 20
    params = {"period": (20, "通道周期")}

    def init(self):
        self.pc_high = self.I(
            lambda: _pd.Series(self.data.High).rolling(self.period).max().values, name="PC_H")
        self.pc_low = self.I(
            lambda: _pd.Series(self.data.Low).rolling(self.period).min().values, name="PC_L")

    def next(self):
        if len(self.data) < self.period + 1:
            return
        pos = (self.data.Close[-1] - self.pc_low[-1]) / (self.pc_high[-1] - self.pc_low[-1] + 1e-10)
        if pos < 0.2 and not self.position:
            self.buy()
        elif pos > 0.8 and self.position:
            self.position.close()
        elif self.position and pos > 0.5:
            self.position.close()
