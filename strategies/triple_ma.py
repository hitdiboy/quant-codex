"""三均线排列策略

逻辑：短>中>长多头排列买入，短<中<长空头排列卖出。
"""

from strategies._base import BaseStrategy
import pandas as pd


class TripleMA(BaseStrategy):
    name = "三均线排列"
    description = "短>中>长多头买入，短<中<长空头卖出"

    fast = 5
    mid = 13
    slow = 34

    params = {
        "fast": (5, "快线周期"),
        "mid": (13, "中线周期"),
        "slow": (34, "慢线周期"),
    }

    def init(self):
        close = self.data.Close
        self.ma_fast = self.I(
            lambda x: pd.Series(x).rolling(self.fast).mean().values,
            close, name=f"MA{self.fast}")
        self.ma_mid = self.I(
            lambda x: pd.Series(x).rolling(self.mid).mean().values,
            close, name=f"MA{self.mid}")
        self.ma_slow = self.I(
            lambda x: pd.Series(x).rolling(self.slow).mean().values,
            close, name=f"MA{self.slow}")

    def next(self):
        if len(self.data) < self.slow + 1:
            return
        fast, mid, slow = self.ma_fast[-1], self.ma_mid[-1], self.ma_slow[-1]
        if fast > mid > slow and not self.position:
            self.buy()
        elif fast < mid < slow and self.position:
            self.position.close()
