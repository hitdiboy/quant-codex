"""均值回归策略

逻辑：价格偏离均线Z个标准差时反向操作——超买卖出、超卖买入。
"""

from strategies._base import BaseStrategy
import pandas as pd


class MeanReversion(BaseStrategy):
    name = "均值回归"
    description = "Z-score超买超卖回归：价格偏离均线时反向操作"

    period = 30
    z_entry = 2.0
    z_exit = 0.5

    params = {
        "period": (30, "计算周期"),
        "z_entry": (2.0, "入场Z值阈值"),
        "z_exit": (0.5, "出场Z值阈值"),
    }

    def init(self):
        close = self.data.Close
        self.z_score = self.I(
            lambda x: ((pd.Series(x) - pd.Series(x).rolling(self.period).mean())
                       / pd.Series(x).rolling(self.period).std()).values,
            close, name="ZScore")

    def next(self):
        if len(self.data) < self.period + 1:
            return
        z = self.z_score[-1]
        if z is None:
            return
        if z < -self.z_entry and not self.position:
            self.buy()
        elif z > self.z_entry and self.position:
            self.position.close()
        elif abs(z) < self.z_exit and self.position:
            self.position.close()
