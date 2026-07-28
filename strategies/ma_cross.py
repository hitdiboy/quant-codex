# 双均线交叉策略
#
# 快线（MA10）上穿慢线（MA20）买入
# 快线下穿慢线卖出
# 最简单的趋势跟随策略，做验证用

from backtesting.lib import crossover as _crossover
from strategies._base import BaseStrategy


class MaCross(BaseStrategy):
    name = "双均线交叉"
    description = "MA10 上穿 MA20 买入，下穿卖出（趋势跟随）"

    fast = 10
    slow = 20

    params = {
        "fast": (10, "快线周期"),
        "slow": (20, "慢线周期"),
    }

    def init(self):
        close = self.data.Close
        self.fast_ma = self.I(
            lambda x: __import__('pandas').Series(x).rolling(self.fast).mean().values,
            close,
            name=f"MA{self.fast}",
        )
        self.slow_ma = self.I(
            lambda x: __import__('pandas').Series(x).rolling(self.slow).mean().values,
            close,
            name=f"MA{self.slow}",
        )

    def next(self):
        if _crossover(self.fast_ma, self.slow_ma):
            self.buy()
        elif _crossover(self.slow_ma, self.fast_ma):
            self.sell()
