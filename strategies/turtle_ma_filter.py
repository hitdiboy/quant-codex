"""海龟+均线过滤策略
海龟突破入场+均线趋势过滤。"""
from strategies._base import BaseStrategy
import pandas as _pd

class TurtleMAFilter(BaseStrategy):
    name = "海龟均线过滤"
    description = "突破N日高点+MA趋势过滤"
    entry_period = 20
    ma_period = 50
    params = {"entry_period": (20, "突破周期"), "ma_period": (50, "过滤均线周期")}

    def init(self):
        self.hh = self.I(
            lambda: _pd.Series(self.data.High).rolling(self.entry_period).max().values, name="HH")
        self.ma = self.I(
            lambda: _pd.Series(self.data.Close).rolling(self.ma_period).mean().values, name="MA")

    def next(self):
        if len(self.data) < max(self.entry_period, self.ma_period) + 1:
            return
        if not self.position:
            if self.data.Close[-1] > self.hh[-2] and self.data.Close[-1] > self.ma[-1]:
                self.buy()
        else:
            if self.data.Close[-1] < self.ma[-1]:
                self.position.close()
