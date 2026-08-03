"""自适应移动平均策略
Kaufman 自适应移动平均 (AMA)，根据市场噪声自动调整速度。"""
from strategies._base import BaseStrategy
import pandas as _pd
import numpy as _np

class AdaptiveMA(BaseStrategy):
    name = "自适应均线"
    description = "Kaufman AMA: 趋势强时快线，震荡时慢线"
    period = 10
    fast_sc = 2
    slow_sc = 30
    params = {"period": (10, "AMA周期"), "fast_sc": (2, "快线平滑系数"), "slow_sc": (30, "慢线平滑系数")}

    def init(self):
        close = _pd.Series(self.data.Close)
        pc = _np.abs(close.diff(self.period)).values
        vol = close.diff().abs().rolling(self.period).sum().values
        ef = _np.where(vol != 0, pc / vol, 0)
        fast = 2.0 / (self.fast_sc + 1)
        slow = 2.0 / (self.slow_sc + 1)
        sc = (ef * (fast - slow) + slow) ** 2
        ama = _np.zeros(len(close))
        ama[:self.period] = close.iloc[:self.period]
        for i in range(self.period, len(close)):
            ama[i] = ama[i-1] + sc[i] * (close.iloc[i] - ama[i-1])
        self.ama = self.I(lambda: ama, name="AMA")

    def next(self):
        if len(self.data) < self.period + 2:
            return
        if self.data.Close[-1] > self.ama[-1] and not self.position:
            self.buy()
        elif self.data.Close[-1] < self.ama[-1] and self.position:
            self.position.close()
