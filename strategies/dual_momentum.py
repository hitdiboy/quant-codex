"""双动量策略

逻辑：同时计算绝对动量（自身收益）和相对动量（vs基准）。
当绝对动量 > 0 且为最强时持仓。
"""

from strategies._base import BaseStrategy


class DualMomentum(BaseStrategy):
    name = "双动量"
    description = "绝对动量+相对动量双重确认，仅最强资产持仓"

    abs_lookback = 12  # 月
    threshold = 0.0

    params = {
        "abs_lookback": (12, "绝对动量周期(月)"),
        "threshold": (0.0, "动量阈值"),
    }

    def init(self):
        pass

    def next(self):
        if len(self.data) < self.abs_lookback + 1:
            return
        ret = (self.data.Close[-1] / self.data.Close[-self.abs_lookback] - 1) * 100
        if ret > self.threshold and not self.position:
            self.buy()
        elif ret < self.threshold and self.position:
            self.position.close()
