"""OBV动量策略
On-Balance Volume 趋势跟随。"""
from strategies._base import BaseStrategy
import pandas as _pd
import numpy as _np

class OBVMomentum(BaseStrategy):
    name = "OBV动量"
    description = "OBV均线上穿买入，下穿卖出"
    fast = 10
    slow = 30
    params = {"fast": (10, "OBV快线"), "slow": (30, "OBV慢线")}

    def init(self):
        c, v = _pd.Series(self.data.Close), _pd.Series(self.data.Volume)
        obv = (_np.sign(c.diff()).fillna(0) * v).cumsum().values
        self.obv = self.I(lambda: obv, name="OBV")
        obv_s = _pd.Series(obv)
        self.fast_obv = self.I(lambda: obv_s.rolling(self.fast).mean().values, name="OBV_Fast")
        self.slow_obv = self.I(lambda: obv_s.rolling(self.slow).mean().values, name="OBV_Slow")

    def next(self):
        from backtesting.lib import crossover
        if crossover(self.fast_obv, self.slow_obv):
            self.buy()
        elif crossover(self.slow_obv, self.fast_obv):
            self.sell()
