"""抛物线SAR策略
PSAR转向时反向交易。"""
from strategies._base import BaseStrategy
import pandas as _pd
import numpy as _np

class ParabolicSAR(BaseStrategy):
    name = "抛物线SAR"
    description = "PSAR转向点交易"
    acceleration = 0.02
    max_acceleration = 0.2
    params = {"acceleration": (0.02, "加速因子"), "max_acceleration": (0.2, "最大加速因子")}

    def init(self):
        h, l = _pd.Series(self.data.High), _pd.Series(self.data.Low)
        psar = _np.full(len(h), _np.nan)
        af = self.acceleration
        trend = 1
        ep = l.iloc[0]
        psar[0] = h.iloc[0]
        for i in range(1, len(h)):
            psar[i] = psar[i-1] + af * (ep - psar[i-1])
            if trend == 1:
                if l.iloc[i] < psar[i]:
                    trend = -1
                    psar[i] = ep
                    ep = l.iloc[i]
                    af = self.acceleration
                elif h.iloc[i] > ep:
                    ep = h.iloc[i]
                    af = min(af + self.acceleration, self.max_acceleration)
            else:
                if h.iloc[i] > psar[i]:
                    trend = 1
                    psar[i] = ep
                    ep = h.iloc[i]
                    af = self.acceleration
                elif l.iloc[i] < ep:
                    ep = l.iloc[i]
                    af = min(af + self.acceleration, self.max_acceleration)
        self.psar = self.I(lambda: psar, name="PSAR")

    def next(self):
        if len(self.data) < 3:
            return
        if self.data.Close[-1] > self.psar[-1] and not self.position:
            self.buy()
        elif self.data.Close[-1] < self.psar[-1] and self.position:
            self.position.close()
