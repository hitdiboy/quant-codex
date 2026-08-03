"""动量过滤突破策略
价格突破前高+动量为正才买入。"""
from strategies._base import BaseStrategy
import pandas as _pd

class MomentumBreakout(BaseStrategy):
    name = "动量突破"
    description = "突破N日高点+过去M日收益率为正才买入"
    breakout_p = 20
    momentum_p = 10
    params = {"breakout_p": (20, "突破周期"), "momentum_p": (10, "动量周期")}

    def init(self):
        self.bh = self.I(
            lambda: _pd.Series(self.data.High).rolling(self.breakout_p).max().values, name="BH")

    def next(self):
        if len(self.data) < max(self.breakout_p, self.momentum_p) + 1:
            return
        mom = (self.data.Close[-1] / self.data.Close[-self.momentum_p] - 1) * 100
        if self.data.Close[-1] > self.bh[-2] and mom > 0 and not self.position:
            self.buy()
        elif mom < -5 and self.position:
            self.position.close()
