"""网格交易策略

逻辑：在价格区间内设置多层网格，跌到网格线买入，涨到网格线卖出。
适合震荡市场，自带止盈止损机制。
"""

from strategies._base import BaseStrategy


class GridTrading(BaseStrategy):
    name = "网格交易"
    description = "价格区间内多层网格，触及买入/卖出线自动交易"

    grid_layers = 5        # 网格层数
    grid_range_pct = 0.10  # 网格总宽度（%）
    position_size = 0.2    # 每层仓位比例

    params = {
        "grid_layers": (5, "网格层数"),
        "grid_range_pct": (0.10, "网格总宽度(百分比)"),
        "position_size": (0.2, "每层仓位比例"),
    }

    def init(self):
        price = self.data.Close[-1]
        half_range = self.grid_range_pct / 2
        self.grid_levels = [
            price * (1 - half_range + i * self.grid_range_pct / (self.grid_layers - 1))
            for i in range(self.grid_layers)
        ]
        self.grid_filled = [False] * self.grid_layers

    def next(self):
        price = self.data.Close[-1]
        for i, level in enumerate(self.grid_levels):
            if price <= level * 0.995 and not self.grid_filled[i]:
                if not self.position:
                    self.buy(size=self.position_size)
                self.grid_filled[i] = True
            elif price >= level * 1.005 and self.grid_filled[i]:
                if self.position:
                    self.position.close()
                self.grid_filled[i] = False