"""通道突破策略

逻辑：价格突破唐奇安通道上轨买入，跌破下轨卖出。
通道宽度 = 前N日最高 - 前N日最低。
"""

from strategies._base import BaseStrategy
import pandas as pd


class ChannelBreakout(BaseStrategy):
    name = "通道突破"
    description = "唐奇安通道突破：上轨买入/下轨卖出"

    period = 20
    exit_period = 10

    params = {
        "period": (20, "通道计算周期"),
        "exit_period": (10, "出场通道周期"),
    }

    def init(self):
        self.upper = self.I(
            lambda x: pd.Series(x).rolling(self.period).max().values,
            self.data.High, name="Upper")
        self.lower = self.I(
            lambda x: pd.Series(x).rolling(self.exit_period).min().values,
            self.data.Low, name="Lower")

    def next(self):
        if len(self.data) < self.period + 1:
            return
        price = self.data.Close[-1]
        if price > self.upper[-1] and not self.position:
            self.buy()
        elif price < self.lower[-1] and self.position:
            self.position.close()