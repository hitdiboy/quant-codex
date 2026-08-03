"""布林带均值回归策略

逻辑：价格超出上轨卖出，跌破下轨买入。
与布林带突破不同——反其道而行，赌价格回归均值。
"""

from strategies._base import BaseStrategy
import pandas as pd


class BollingerReversion(BaseStrategy):
    name = "布林带均值回归"
    description = "价格超出上轨卖/跌破下轨买，赌均值回归"

    period = 20
    std_mult = 2.0

    params = {
        "period": (20, "布林带周期"),
        "std_mult": (2.0, "标准差倍数"),
    }

    def init(self):
        close = self.data.Close
        self.upper = self.I(
            lambda x: (pd.Series(x).rolling(self.period).mean()
                       + pd.Series(x).rolling(self.period).std() * self.std_mult).values,
            close, name="Upper")
        self.lower = self.I(
            lambda x: (pd.Series(x).rolling(self.period).mean()
                       - pd.Series(x).rolling(self.period).std() * self.std_mult).values,
            close, name="Lower")

    def next(self):
        if len(self.data) < self.period + 1:
            return
        price = self.data.Close[-1]
        if price < self.lower[-1] and not self.position:
            self.buy()
        elif price > self.upper[-1] and self.position:
            self.position.close()