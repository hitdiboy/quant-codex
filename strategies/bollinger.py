"""布林带突破策略

逻辑：价格触及下轨买入，触及上轨卖出。
"""

from strategies._base import BaseStrategy
import pandas as _pd


class BollingerBreakout(BaseStrategy):
    name = "布林带突破"
    description = "价格触及下轨买/上轨卖，通道突破跟踪趋势"

    period = 20
    std_mult = 2.0

    params = {
        "period": (20, "布林带周期"),
        "std_mult": (2.0, "标准差倍数"),
    }

    def init(self):
        close = self.data.Close
        ma = _pd.Series(close).rolling(self.period).mean()
        std = _pd.Series(close).rolling(self.period).std()
        self.upper = self.I(lambda x: (_pd.Series(x).rolling(self.period).mean()
                                       + _pd.Series(x).rolling(self.period).std() * self.std_mult).values,
                            close, name="Upper")
        self.lower = self.I(lambda x: (_pd.Series(x).rolling(self.period).mean()
                                       - _pd.Series(x).rolling(self.period).std() * self.std_mult).values,
                            close, name="Lower")
        self.mid = self.I(lambda x: _pd.Series(x).rolling(self.period).mean().values,
                          close, name="Mid")

    def next(self):
        if len(self.data) < self.period + 1:
            return
        price = self.data.Close[-1]
        if price <= self.lower[-1] and not self.position:
            self.buy()
        elif price >= self.upper[-1] and self.position:
            self.position.close()
