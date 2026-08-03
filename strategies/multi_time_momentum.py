"""多时间框架动量策略
短中长三周期动量信号综合。"""
from strategies._base import BaseStrategy

class MultiTimeMomentum(BaseStrategy):
    name = "多周期动量"
    description = "短/中/长三周期动量，多数看多则买"
    short = 5
    mid = 20
    long = 60
    params = {"short": (5, "短期"), "mid": (20, "中期"), "long": (60, "长期")}

    def init(self):
        pass

    def next(self):
        if len(self.data) < self.long + 1:
            return
        s = (self.data.Close[-1] / self.data.Close[-self.short] - 1) > 0
        m = (self.data.Close[-1] / self.data.Close[-self.mid] - 1) > 0
        l = (self.data.Close[-1] / self.data.Close[-self.long] - 1) > 0
        votes = sum([s, m, l])
        if votes >= 2 and not self.position:
            self.buy()
        elif votes < 2 and self.position:
            self.position.close()
