"""龙首阴策略 — 龙头股连续涨停后首阴博弈

核心逻辑：
1. 连续涨停≥N日后，首次出现阴线（含假阴线）
2. 首阴日试探仓入场(30%)，设ATR止损
3. 次日反包确认则加仓(+30%)，否则时间止损离场
"""

from strategies._base import BaseStrategy
import numpy as np
import pandas as pd


class DragonFirstYin(BaseStrategy):
    name = "龙首阴"
    description = "连续涨停后首阴博弈第二波拉升"
    custom_id = "C001"

    # === 参数 ===
    min_limit_ups = 1
    max_vol_ratio = 3.0
    use_fake_yin = True
    stop_loss_atr = 3.0
    take_profit_atr = 6.0
    atr_period = 14
    entry_pct = 0.3
    add_pct = 0.3
    max_hold_days = 5

    params = {
        "min_limit_ups": (1, "最少连续涨停数"),
        "max_vol_ratio": (3.0, "首阴日最大量比(倍)"),
        "use_fake_yin": (True, "是否认假阴线"),
        "stop_loss_atr": (3.0, "ATR止损倍数"),
        "take_profit_atr": (6.0, "ATR止盈倍数"),
        "atr_period": (14, "ATR周期"),
        "entry_pct": (0.3, "试探仓比例"),
        "add_pct": (0.3, "反包加仓比例"),
        "max_hold_days": (5, "最大持仓天数(未反包则离场)"),
    }

    def init(self):
        close = self.data.Close
        high = self.data.High
        low = self.data.Low
        volume = self.data.Volume
        open_p = self.data.Open

        # 连续涨停计数
        streak_arr = np.zeros(len(close))
        cnt = 0
        for i in range(1, len(close)):
            if close[i] / close[i - 1] - 1 >= 0.095:
                cnt += 1
            else:
                cnt = 0
            streak_arr[i] = cnt
        self.streak = self.I(lambda: streak_arr, name="LimitStreak")

        # 阴线判断：真阴(close<open) 或 假阴(close>prev_close但close<open)
        is_yin = close < open_p
        is_fake_yin = (close > np.roll(close, 1)) & (close < open_p)
        self.is_yin = self.I(
            lambda: is_yin | (is_fake_yin if self.use_fake_yin else False),
            name="IsYin"
        )

        # ATR
        tr = np.maximum(
            high - low,
            np.maximum(
                abs(high - np.roll(close, 1)),
                abs(low - np.roll(close, 1)),
            )
        )
        tr[0] = 0
        self.atr = self.I(
            lambda: pd.Series(tr).rolling(self.atr_period).mean().values,
            name="ATR"
        )

        # 5日均量
        self.vol_ma5 = self.I(
            lambda: pd.Series(volume).rolling(5).mean().values,
            name="VolMA5"
        )

        # 运行状态
        self._yin_high = None
        self._entry_bar = None

    def next(self):
        if len(self.data) < max(self.atr_period, 20) + 1:
            return

        i = -1
        close = float(self.data.Close[i])
        prev_close = float(self.data.Close[-2])
        open_p = float(self.data.Open[i])
        high = float(self.data.High[i])
        volume = float(self.data.Volume[i])
        atr_val = float(self.atr[i])
        vol_ma5_val = float(self.vol_ma5[i])
        streak_val = int(self.streak[i])
        streak_prev = int(self.streak[-2])  # 昨日的连板数（关键修复）
        is_yin = bool(self.is_yin[i])
        is_limit = (close / prev_close - 1) >= 0.095

        # === 持仓管理 ===
        if self.position:
            # 反包确认 → 加仓
            if self._yin_high is not None and close > self._yin_high:
                add_cash = self.equity * self.add_pct
                add_shares = int(add_cash / close / 100) * 100
                if add_shares >= 100:
                    self.buy(size=add_shares)
                self._yin_high = None  # 反包确认后重置

            # 时间止损：持仓超过max_hold_days未反包则离场
            if self._entry_bar is not None:
                bars_held = len(self.data) - self._entry_bar
                if bars_held > self.max_hold_days and self._yin_high is not None:
                    self.position.close()
                    return

        # === 首阴检测 + 试探仓入场 ===
        if streak_prev >= self.min_limit_ups and not is_limit and is_yin:
            not_limit_down = close > prev_close * 0.905
            vol_ok = vol_ma5_val == 0 or volume <= vol_ma5_val * self.max_vol_ratio
            atr_ok = atr_val > 0 and (atr_val / close) < 0.12

            if not_limit_down and vol_ok and atr_ok and not self.position:
                entry_cash = self.equity * self.entry_pct
                n_shares = int(entry_cash / close / 100) * 100
                if n_shares >= 100:
                    sl = close - self.stop_loss_atr * atr_val
                    tp = close + self.take_profit_atr * atr_val
                    self.buy(size=n_shares, sl=sl, tp=tp)
                    self._yin_high = high
                    self._entry_bar = len(self.data)
