"""动量策略

逻辑：计算过去N日收益率，正动量买入，负动量卖出/空仓。
"""

from strategies._base import BaseStrategy


class Momentum(BaseStrategy):
    name = "动量策略"
    description = "过去N日收益率为正买入，为负空仓"

    lookback = 20
    threshold = 0.0

    params = {
        "lookback": (20, "动量计算周期"),
        "threshold": (0.0, "动量阈值(收益超过此值才买入)"),
    }

    def init(self):
        pass

    def next(self):
        if len(self.data) < self.lookback + 1:
            return
        ret = (self.data.Close[-1] / self.data.Close[-self.lookback] - 1) * 100
        if ret > self.threshold and not self.position:
            self.buy()
        elif ret < self.threshold and self.position:
            self.position.close()
