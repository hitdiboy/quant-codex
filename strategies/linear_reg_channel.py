"""线性回归通道策略
价格偏离线性回归线超过N标准差时反向交易。"""
from strategies._base import BaseStrategy
import pandas as _pd
import numpy as _np

class LinearRegChannel(BaseStrategy):
    name = "线性回归通道"
    description = "价格偏离回归线2sigma反向操作"
    period = 20
    std_mult = 2.0
    params = {"period": (20, "回归周期"), "std_mult": (2.0, "标准差倍数")}

    def init(self):
        c = _pd.Series(self.data.Close)
        x = _np.arange(self.period)
        def reg_line(s):
            if len(s) < self.period:
                return _np.full(len(s), _np.nan)
            r = _np.full(len(s), _np.nan)
            for i in range(self.period - 1, len(s)):
                y = s[i-self.period+1:i+1]
                slope, intercept = _np.polyfit(x, y, 1)
                r[i] = slope * (self.period - 1) + intercept
            return r
        self.reg = self.I(lambda: reg_line(c.values), name="Reg")
        residuals = c - _pd.Series(self.reg)
        std = residuals.rolling(self.period).std()
        self.reg_u = self.I(lambda: (self.reg + std * self.std_mult).values, name="Reg_U")
        self.reg_l = self.I(lambda: (self.reg - std * self.std_mult).values, name="Reg_L")

    def next(self):
        if len(self.data) < self.period + 1:
            return
        if self.data.Close[-1] < self.reg_l[-1] and not self.position:
            self.buy()
        elif self.data.Close[-1] > self.reg_u[-1] and self.position:
            self.position.close()
