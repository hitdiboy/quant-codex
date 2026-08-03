"""肯特纳通道策略
EMA + ATR带宽通道，突破上下轨交易。"""
from strategies._base import BaseStrategy
import pandas as _pd
import numpy as _np

class KeltnerChannel(BaseStrategy):
    name = "肯特纳通道"
    description = "突破中轨+ATR上轨买入，跌破下轨卖出"
    period = 20
    atr_mult = 2.0
    params = {"period": (20, "EMA+ATR周期"), "atr_mult": (2.0, "ATR倍数")}

    def init(self):
        h, l, c = _pd.Series(self.data.High), _pd.Series(self.data.Low), _pd.Series(self.data.Close)
        tr = _np.maximum(h - l, _np.maximum(_np.abs(h - c.shift(1)), _np.abs(l - c.shift(1))))
        atr = tr.rolling(self.period).mean()
        ema = c.ewm(span=self.period, adjust=False).mean()
        self.kc_mid = self.I(lambda: ema.values, name="KC_Mid")
        self.kc_upper = self.I(lambda: (ema + atr * self.atr_mult).values, name="KC_U")
        self.kc_lower = self.I(lambda: (ema - atr * self.atr_mult).values, name="KC_L")

    def next(self):
        if len(self.data) < self.period:
            return
        if self.data.Close[-1] > self.kc_upper[-1] and not self.position:
            self.buy()
        elif self.data.Close[-1] < self.kc_lower[-1] and self.position:
            self.position.close()
