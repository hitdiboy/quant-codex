"""三重过滤系统
Alexander Elder: 长期MACD趋势+中期RSI+短期突破入场。"""
from strategies._base import BaseStrategy
import pandas as _pd
import numpy as _np

class TripleScreen(BaseStrategy):
    name = "三重过滤"
    description = "Elder三重：长期MACD趋势+中期RSI+短期突破"
    long_p = 50
    mid_p = 20
    short_p = 5
    params = {"long_p": (50, "长期"), "mid_p": (20, "中期"), "short_p": (5, "短期")}

    def init(self):
        c = _pd.Series(self.data.Close)
        ef = c.ewm(span=12, adjust=False).mean()
        es = c.ewm(span=26, adjust=False).mean()
        macd = (ef - es).values
        self.long_trend = self.I(lambda: macd, name="LT")

        dc = c.diff()
        rg = dc.where(dc > 0, 0).rolling(14).mean()
        rl = (-dc.where(dc < 0, 0)).rolling(14).mean()
        rsi = (100 - 100 / (1 + rg / rl.replace(0, _np.nan))).values
        self.mid_rsi = self.I(lambda: rsi, name="MR")
        self.short_h = self.I(
            lambda: c.rolling(self.short_p).max().values, name="SH")

    def next(self):
        if len(self.data) < self.long_p + 1:
            return
        if self.long_trend[-1] > 0 and self.mid_rsi[-1] < 30 and not self.position:
            self.buy()
        elif self.long_trend[-1] < 0 and self.mid_rsi[-1] > 70 and not self.position:
            self.sell()
        elif self.position and abs(self.mid_rsi[-1] - 50) < 5:
            self.position.close()
