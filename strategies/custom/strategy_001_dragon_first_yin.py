
# -*- coding: utf-8 -*-
"""龙首阴策略 v5 — 信号强度评分 + 动态仓位 + 板块侧重"""

from strategies._base import BaseStrategy
import numpy as np
import pandas as pd


class DragonFirstYin(BaseStrategy):
    name = "龙首阴"
    description = "连续涨停后首阴博弈第二波拉升(v5 — 信号评分动态仓位)"
    custom_id = "C001"

    # ---- 核心参数（已通过板块分析+参数测试优化） ----
    min_limit_ups = 2
    max_vol_ratio = 2.5
    limit_up_threshold = 0.098
    use_fake_yin = True
    atr_ratio_limit = 0.12
    yin_depth_pct = -8.0
    stop_loss_atr = 3.0
    take_profit_atr = 8.0
    atr_period = 14
    entry_pct = 0.2
    max_hold_days = 5
    use_market_filter = True

    # ---- 加仓/等待参数 ----
    add_window_days = 5
    add_split_batches = 3
    real_yin_wait_days = 3

    # ---- 信号强度评分参数(v5新增) ----
    use_signal_scoring = True
    base_entry_pct = 0.10
    max_entry_pct = 0.30

    params = {
        "min_limit_ups": (2, "最少连续涨停数"),
        "max_vol_ratio": (2.5, "首阴日最大量比(倍)"),
        "limit_up_threshold": (0.098, "涨停判定阈值"),
        "use_fake_yin": (True, "是否认假阴线"),
        "atr_ratio_limit": (0.12, "ATR/股价上限"),
        "stop_loss_atr": (3.0, "ATR止损倍数"),
        "take_profit_atr": (8.0, "ATR止盈倍数"),
        "atr_period": (14, "ATR周期"),
        "entry_pct": (0.2, "试探仓比例(评分版用base/max_entry_pct)"),
        "max_hold_days": (5, "最大持仓天数"),
        "use_market_filter": (True, "是否启用大盘状态过滤"),
        "yin_depth_pct": (-8.0, "首阴最深跌幅%(相对上个涨停收盘)"),
        "add_window_days": (5, "加仓窗口期(天)"),
        "add_split_batches": (3, "加仓分批次数"),
        "real_yin_wait_days": (3, "真阴等待反包天数"),
        "use_signal_scoring": (True, "启用信号强度评分"),
        "base_entry_pct": (0.10, "最低入场比例(评分0分时)"),
        "max_entry_pct": (0.30, "最高入场比例(评分100分时)"),
    }

    def _calc_signal_score(self, streak, vol_ratio, yin_depth, atr_ratio, market_ok):
        """信号强度评分 0-100分"""
        s = 0.0
        # 1) 连板数(满分30): 2板=15, 3板=22, 4板=27, 5板+=30
        if streak >= 5: s += 30
        elif streak == 4: s += 27
        elif streak == 3: s += 22
        elif streak >= 2: s += 15
        else: s += 5

        # 2) 缩量程度(满分20): 量比越低越好
        if vol_ratio <= 0.5: s += 20
        elif vol_ratio <= 0.7: s += 17
        elif vol_ratio <= 1.0: s += 14
        elif vol_ratio <= 1.5: s += 10
        elif vol_ratio <= 2.0: s += 6
        elif vol_ratio <= 2.5: s += 3

        # 3) 阴线深度(满分20): 越浅/假阴越好
        if yin_depth >= 0: s += 20
        elif yin_depth >= -2: s += 16
        elif yin_depth >= -4: s += 12
        elif yin_depth >= -6: s += 8
        elif yin_depth >= -8: s += 4

        # 4) ATR稳定性(满分15): 波动越小越稳
        if atr_ratio <= 0.03: s += 15
        elif atr_ratio <= 0.06: s += 11
        elif atr_ratio <= 0.09: s += 7
        elif atr_ratio <= 0.12: s += 3

        # 5) 大盘状态(满分15)
        if market_ok: s += 15

        return min(s, 100.0)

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
            if close[i] / close[i - 1] - 1 >= self.limit_up_threshold:
                cnt += 1
            else:
                cnt = 0
            streak_arr[i] = cnt
        self.streak = self.I(lambda: streak_arr, name="LimitStreak")

        # 阴线判定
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

        # 状态变量
        self._yin_high = None
        self._entry_bar = None
        self._add_counts = []
        self._real_yin_signal = None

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
        streak_prev = int(self.streak[-2])
        is_yin = bool(self.is_yin[i])
        is_limit = (close / prev_close - 1) >= self.limit_up_threshold
        is_real_yin = is_yin and (close < prev_close)

        # 大盘过滤
        market_ok = True
        if self.use_market_filter:
            if hasattr(self.data, "market_above_ma60"):
                val = self.data.market_above_ma60[i]
                if hasattr(val, "__len__"):
                    val = val[0]
                market_ok = bool(val)
                if not market_ok:
                    return

        # ---- 公共条件检查 ----
        not_limit_down = close > prev_close * (1 - self.limit_up_threshold - 0.005)
        vol_ratio = volume / vol_ma5_val if vol_ma5_val > 0 else 99
        vol_ok = vol_ma5_val == 0 or volume <= vol_ma5_val * self.max_vol_ratio
        atr_ratio = atr_val / close if close > 0 else 1
        atr_ok = atr_val > 0 and atr_ratio < self.atr_ratio_limit

        # 深度检查
        if streak_prev >= 1 and self.yin_depth_pct < 0:
            limit_close = float(self.data.Close[-(streak_prev + 1)])
            yin_depth = (close - limit_close) / limit_close * 100
            depth_ok = yin_depth >= self.yin_depth_pct
        else:
            yin_depth = 0
            depth_ok = True

        basic_ok = not_limit_down and vol_ok and atr_ok and depth_ok

        # ---- 信号强度评分 ----
        if self.use_signal_scoring:
            score = self._calc_signal_score(
                streak_prev, vol_ratio, yin_depth, atr_ratio, market_ok
            )
            # 评分→动态仓位比例
            pct_range = self.max_entry_pct - self.base_entry_pct
            dynamic_pct = self.base_entry_pct + pct_range * (score / 100.0)
        else:
            score = 50
            dynamic_pct = self.entry_pct

        # ============ 信号处理流程 ============

        # 1) 真阴信号记录
        if (streak_prev >= self.min_limit_ups and not is_limit and
            is_real_yin and basic_ok and not self.position):
            self._real_yin_signal = (len(self.data) - 1, prev_close, high, dynamic_pct)

        # 2) 真阴等待反包入场
        if self._real_yin_signal is not None and not self.position:
            sig_bar, sig_prev_close, sig_high, sig_pct = self._real_yin_signal
            bars_waited = len(self.data) - 1 - sig_bar

            if 0 < bars_waited <= self.real_yin_wait_days:
                if close >= sig_prev_close:
                    entry_cash = self.equity * sig_pct
                    n_shares = int(entry_cash / close / 100) * 100
                    if n_shares >= 100:
                        sl = close - self.stop_loss_atr * atr_val
                        tp = close + self.take_profit_atr * atr_val
                        self.buy(size=n_shares, sl=sl, tp=tp)
                        self._yin_high = sig_high
                        self._entry_bar = len(self.data) - 1
                        self._real_yin_signal = None
                        self._add_counts = []
            elif bars_waited > self.real_yin_wait_days:
                self._real_yin_signal = None

        # 3) 假阴/非真阴直接入场
        if (streak_prev >= self.min_limit_ups and not is_limit and
            is_yin and not is_real_yin and basic_ok and
            not self.position and self._real_yin_signal is None):
            entry_cash = self.equity * dynamic_pct
            n_shares = int(entry_cash / close / 100) * 100
            if n_shares >= 100:
                sl = close - self.stop_loss_atr * atr_val
                tp = close + self.take_profit_atr * atr_val
                self.buy(size=n_shares, sl=sl, tp=tp)
                self._yin_high = high
                self._entry_bar = len(self.data) - 1
                self._add_counts = []

        # ============ 持仓管理 ============

        if self.position:
            # 分批加仓：窗口期内分多批，每批10%
            if self._yin_high is not None and self._entry_bar is not None:
                bars_since_entry = len(self.data) - self._entry_bar
                if (bars_since_entry <= self.add_window_days and
                    close > self._yin_high and
                    len(self._add_counts) < self.add_split_batches):
                    batch_pct = 0.1
                    add_cash = self.equity * batch_pct
                    add_shares = int(add_cash / close / 100) * 100
                    if add_shares >= 100:
                        self.buy(size=add_shares)
                        self._add_counts.append(len(self.data) - 1)
                        self._yin_high = high

            # 时间止损+逐批减仓
            if self._entry_bar is not None:
                bars_held = len(self.data) - self._entry_bar
                if bars_held > self.max_hold_days:
                    if (len(self._add_counts) > 0 and
                        bars_held <= self.max_hold_days + 2):
                        self.sell(size=self.position.size // 3)
                    else:
                        self.position.close()
