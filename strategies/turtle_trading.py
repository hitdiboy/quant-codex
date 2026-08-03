"""海龟交易策略

逻辑：突破前N日最高价买入，跌破前M日最低价卖出。
加减仓：每突破0.5ATR加仓一次，最多加3次。
"""

from strategies._base import BaseStrategy
import pandas as pd


class TurtleTrading(BaseStrategy):
    name = "海龟交易"
    description = "突破前N日高点买入/低点卖出，ATR加减仓"

    entry_period = 20     # 入场突破周期
    exit_period = 10      # 出场突破周期
    atr_period = 20       # ATR计算周期
    add_unit_pct = 0.5    # 加仓ATR倍数
    max_adds = 3          # 最大加仓次数

    params = {
        "entry_period": (20, "入场突破周期"),
        "exit_period": (10, "出场突破周期"),
        "atr_period": (20, "ATR周期"),
        "add_unit_pct": (0.5, "加仓ATR倍数"),
        "max_adds": (3, "最大加仓次数"),
    }

    def init(self):
        self.entry_high = self.I(
            lambda x: pd.Series(x).rolling(self.entry_period).max().values,
            self.data.High, name="EntryHigh")
        self.exit_low = self.I(
            lambda x: pd.Series(x).rolling(self.exit_period).min().values,
            self.data.Low, name="ExitLow")
        self.atr = self.I(
            lambda h, l, c: pd.DataFrame({
                "hl": pd.Series(h) - pd.Series(l),
                "hc": abs(pd.Series(h) - pd.Series(c).shift()),
                "lc": abs(pd.Series(l) - pd.Series(c).shift()),
            }).max(axis=1).rolling(self.atr_period).mean().values,
            self.data.High, self.data.Low, self.data.Close, name="ATR")
        self.add_count = 0
        self._entry_price = 0.0  # 手动跟踪入场价，替代 self.position.price

    def next(self):
        if len(self.data) < max(self.entry_period, self.atr_period) + 1:
            return
        price = self.data.Close[-1]
        # 入场
        if price > self.entry_high[-1] and not self.position:
            self.buy()
            self._entry_price = self.data.Close[-1]
            self.add_count = 0
        # 加仓
        elif self.position and self.add_count < self.max_adds:
            entry_price = self._entry_price
            if price >= entry_price + self.atr[-1] * self.add_unit_pct:
                self.buy()
                # 加权平均入场价
                self._entry_price = (self._entry_price * self.add_count + price) / (self.add_count + 1)
                self.add_count += 1
        # 出场
        if price < self.exit_low[-1] and self.position:
            self.position.close()
            self._entry_price = 0.0
            self.add_count = 0
