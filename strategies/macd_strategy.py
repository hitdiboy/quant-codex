"""MACD 策略

逻辑：DIF上穿DEA买入，DIF下穿DEA卖出。
附带零轴过滤选项。
"""

from strategies._base import BaseStrategy
import math
import pandas as pd


class MACDStrategy(BaseStrategy):
    name = "MACD"
    description = "DIF上穿DEA买入/下穿卖出，零轴辅助过滤"

    fast = 12
    slow = 26
    signal = 9
    zero_filter = False

    params = {
        "fast": (12, "快线EMA周期"),
        "slow": (26, "慢线EMA周期"),
        "signal": (9, "信号线周期"),
        "zero_filter": (False, "零轴过滤(仅零线上方开仓)"),
    }

    def init(self):
        close = self.data.Close
        self.dif = self.I(
            lambda x: (pd.Series(x).ewm(span=self.fast, adjust=False).mean().values
                       - pd.Series(x).ewm(span=self.slow, adjust=False).mean().values),
            close, name="DIF")
        self.dea = self.I(
            lambda x: pd.Series(x).ewm(span=self.signal, adjust=False).mean().values,
            close, name="DEA")

    def next(self):
        if len(self.data) < self.slow + 1:
            return
        if math.isnan(self.dif[-1]) or math.isnan(self.dea[-1]):
            return
        # DIF上穿DEA
        if self.dif[-2] < self.dea[-2] and self.dif[-1] > self.dea[-1]:
            if not self.zero_filter or self.dif[-1] > 0:
                self.buy()
        # DIF下穿DEA
        elif self.dif[-2] > self.dea[-2] and self.dif[-1] < self.dea[-1]:
            if self.position:
                self.position.close()
