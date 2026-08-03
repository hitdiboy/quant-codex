"""量价突破策略
价格突破均线+成交量放大确认。"""
from strategies._base import BaseStrategy
import pandas as _pd

class VolumeBreakout(BaseStrategy):
    name = "量价突破"
    description = "价格突破MA+成交量超过均量N倍时买入"
    period = 20
    vol_mult = 1.5
    params = {"period": (20, "均线周期"), "vol_mult": (1.5, "成交量倍数")}

    def init(self):
        c = _pd.Series(self.data.Close)
        v = _pd.Series(self.data.Volume)
        self.ma = self.I(lambda: c.rolling(self.period).mean().values, name="MA")
        self.avg_vol = self.I(lambda: v.rolling(self.period).mean().values, name="AvgVol")

    def next(self):
        if len(self.data) < self.period + 1:
            return
        price, ma, vol, avg = self.data.Close[-1], self.ma[-1], self.data.Volume[-1], self.avg_vol[-1]
        if avg == 0:
            return
        if price > ma and vol > avg * self.vol_mult and not self.position:
            self.buy()
        elif price < ma and self.position:
            self.position.close()
