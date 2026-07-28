"""波动率突破策略

逻辑：价格突破前N日最高价买入，跌破前N日最低价卖出。
ATR作为波动率过滤器——波动率过低时不开仓。
"""

from strategies._base import BaseStrategy
import pandas as _pd


class VolatilityBreakout(BaseStrategy):
    name = "波动率突破"
    description = "突破前N日高点买入/低点卖出，ATR过滤低波动区间"

    lookback = 20
    atr_period = 14
    atr_mult = 1.0

    params = {
        "lookback": (20, "突破窗口"),
        "atr_period": (14, "ATR周期"),
        "atr_mult": (1.0, "ATR倍数过滤器"),
    }

    def init(self):
        self.atr = self.I(lambda h, l, c: _pd.DataFrame({
            "hl": _pd.Series(h) - _pd.Series(l),
            "hc": abs(_pd.Series(h) - _pd.Series(c).shift()),
            "lc": abs(_pd.Series(l) - _pd.Series(c).shift()),
        }).max(axis=1).rolling(self.atr_period).mean().values,
                          self.data.High, self.data.Low, self.data.Close, name="ATR")
        self.upper_band = self.I(lambda x: _pd.Series(x).rolling(self.lookback).max().values,
                                 self.data.High, name="UpperBand")
        self.lower_band = self.I(lambda x: _pd.Series(x).rolling(self.lookback).min().values,
                                 self.data.Low, name="LowerBand")

    def next(self):
        if len(self.data) < max(self.lookback, self.atr_period) + 1:
            return
        if self.atr[-1] < _pd.Series(self.data.Close).pct_change().rolling(self.atr_period).std().iloc[-1] * self.atr_mult:
            return
        price = self.data.Close[-1]
        if price > self.upper_band[-1] and not self.position:
            self.buy()
        elif price < self.lower_band[-1] and self.position:
            self.position.close()
