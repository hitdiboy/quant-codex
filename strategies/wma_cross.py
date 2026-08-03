"""加权移动平均交叉
WMA 代替 SMA，更注重近期价格。"""
from strategies._base import BaseStrategy
import pandas as _pd
import numpy as _np

class WmaCross(BaseStrategy):
    name = "加权均线交叉"
    description = "WMA5 上穿 WMA20 买入，下穿卖出"
    fast = 5
    slow = 20
    params = {"fast": (5, "快线周期"), "slow": (20, "慢线周期")}

    @staticmethod
    def _wma(s, n):
        w = _np.arange(1, n + 1)
        return s.rolling(n).apply(lambda x: _np.dot(x, w) / w.sum(), raw=True)

    def init(self):
        c = _pd.Series(self.data.Close)
        self.fast_wma = self.I(lambda: self._wma(c, self.fast).values, name=f"WMA{self.fast}")
        self.slow_wma = self.I(lambda: self._wma(c, self.slow).values, name=f"WMA{self.slow}")

    def next(self):
        from backtesting.lib import crossover
        if crossover(self.fast_wma, self.slow_wma):
            self.buy()
        elif crossover(self.slow_wma, self.fast_wma):
            self.sell()
