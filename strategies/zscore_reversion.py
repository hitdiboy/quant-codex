"""Z-Score均值回归策略
价格偏离均线超过N个标准差时反向操作。"""
from strategies._base import BaseStrategy
import pandas as _pd
import numpy as _np

class ZScoreReversion(BaseStrategy):
    name = "Z分数回归"
    description = "价格vs均线z-score超过阈值时反向交易"
    period = 20
    entry_z = 2.0
    exit_z = 0.5
    params = {"period": (20, "均线周期"), "entry_z": (2.0, "入场z阈值"), "exit_z": (0.5, "出场z阈值")}

    def init(self):
        c = _pd.Series(self.data.Close)
        ma = c.rolling(self.period).mean()
        sd = c.rolling(self.period).std()
        z = ((c - ma) / sd.replace(0, _np.nan)).values
        self.z = self.I(lambda: z, name="ZScore")

    def next(self):
        if len(self.data) < self.period + 1:
            return
        z = self.z[-1]
        if z < -self.entry_z and not self.position:
            self.buy()
        elif z > self.entry_z and not self.position:
            self.sell()
        elif self.position:
            if (self.position.is_long and z > -self.exit_z) or                (self.position.is_short and z < self.exit_z):
                self.position.close()
