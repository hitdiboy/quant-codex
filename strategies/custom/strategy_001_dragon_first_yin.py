# -*- coding: utf-8 -*-
"""龙首阴策略 v14 — 创小科+仓位管理+移动止损4%+持有10天"""

from strategies._base import BaseStrategy
import numpy as np
import pandas as pd


class DragonFirstYin(BaseStrategy):
    name = "龙首阴"
    description = "龙首阴v14-创小科+仓位管理+8%止盈"
    custom_id = "C001"

    # ---- 板块限定（v11: 仅创业板/中小板/科创板） ----
    stock_code = ""
    allowed_boards = ["创业板", "中小板", "科创板"]

    @staticmethod
    def classify_board(code):
        if code.startswith("688"): return "科创板"
        if code.startswith("300"): return "创业板"
        if code.startswith("002"): return "中小板"
        return "其他"

    # ---- 核心参数（v6最佳参数回归） ----
    min_limit_ups = 2
    max_vol_ratio = 2.0
    limit_up_threshold = 0.098
    only_fake_yin = False       # v11: 只做假阴线
    atr_ratio_limit = 0.18
    yin_depth_pct = -12.0
    stop_loss_atr = 3.0
    take_profit_atr = 3.0
    atr_period = 14
    entry_pct = 0.10
    max_hold_days = 10
    use_market_filter = False

    # ---- 加仓/等待 ----
    add_window_days = 5
    add_split_batches = 2
    real_yin_wait_days = 0

    # ---- 信号强度评分（仓位管理，不砍信号） ----
    use_signal_scoring = True
    base_entry_pct = 0.10
    max_entry_pct = 0.20

    use_trend_filter = False
    params = {
        "min_limit_ups": (2, "最少连续涨停数"),
        "max_vol_ratio": (2.0, "首阴日最大量比(倍)"),
        "limit_up_threshold": (0.098, "涨停判定阈值"),
        "only_fake_yin": (False, "包含真阴线"),
        "atr_ratio_limit": (0.18, "ATR/股价上限"),
        "stop_loss_atr": (3.0, "ATR止损倍数"),
        "take_profit_atr": (4.0, "ATR止盈倍数"),
        "atr_period": (14, "ATR周期"),
        "entry_pct": (0.10, "试探仓比例"),
        "max_hold_days": (10, "最大持仓天数"),
        "use_market_filter": (False, "大盘过滤"),
        "yin_depth_pct": (-12.0, "首阴最深跌幅%"),
        "add_window_days": (5, "加仓窗口期(天)"),
        "add_split_batches": (2, "加仓分批次数"),
        "real_yin_wait_days": (0, "等待天数"),
        "use_signal_scoring": (True, "启用信号强度评分"),
        "base_entry_pct": (0.10, "最低入场比例"),
        "stock_code": ("", "股票代码"),
        "allowed_boards": (["创业板", "中小板", "科创板"], "允许交易板块"),
        "use_trend_filter": (False, "趋势过滤"),
        "max_entry_pct": (0.20, "最高入场比例"),
    }

    def _calc_signal_score(self, streak, vol_ratio, yin_depth, atr_ratio, market_ok):
        s = 0.0
        if streak >= 5: s += 30
        elif streak == 4: s += 27
        elif streak == 3: s += 22
        elif streak >= 2: s += 15
        else: s += 5

        if vol_ratio <= 0.3: s += 20
        elif vol_ratio <= 0.5: s += 17
        elif vol_ratio <= 0.7: s += 14
        elif vol_ratio <= 1.0: s += 10
        elif vol_ratio <= 1.5: s += 6
        elif vol_ratio <= 2.0: s += 3

        if yin_depth >= 0: s += 20
        elif yin_depth >= -2: s += 16
        elif yin_depth >= -4: s += 12
        elif yin_depth >= -6: s += 8
        elif yin_depth >= -8: s += 4

        if atr_ratio <= 0.03: s += 15
        elif atr_ratio <= 0.06: s += 11
        elif atr_ratio <= 0.09: s += 7
        elif atr_ratio <= 0.12: s += 3

        if market_ok: s += 15

        return min(s, 100.0)

    def init(self):
        close = self.data.Close
        high = self.data.High
        low = self.data.Low
        volume = self.data.Volume
        open_p = self.data.Open

        # ---- board dynamic params ----
        if self.stock_code:
            prefix = self.stock_code[:3]
            if prefix == "688":
                self.limit_up_threshold = 0.198
                self.atr_ratio_limit = 0.20
                self.stop_loss_atr = 2.5
                self.take_profit_atr = 4.0
                self.yin_depth_pct = -15.0
                self.min_limit_ups = 1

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

        # 阴线判定（v11: 只做假阴线）
        is_fake_yin = (close > np.roll(close, 1)) & (close < open_p)
        if self.only_fake_yin:
            self.is_yin = self.I(lambda: is_fake_yin, name="IsYin")
        else:
            is_yin = close < open_p
            self.is_yin = self.I(
                lambda: is_yin | (is_fake_yin if True else False),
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
        self._pending_entry = None
        self._trail_high = 0.0
        self._entry_price = 0.0

        # 板块限定检查
        self._board_ok = True
        if self.stock_code:
            board = self.classify_board(self.stock_code)
            self._board_ok = board in self.allowed_boards

    def next(self):
        if len(self.data) < max(self.atr_period, 20) + 1:
            return

        if not self._board_ok:
            return

        i = -1
        close = float(self.data.Close[i])
        prev_close = float(self.data.Close[-2])
        open_p = float(self.data.Open[i])
        high = float(self.data.High[i])
        volume = float(self.data.Volume[i])
        atr_val = float(self.atr[i])
        vol_ma5_val = float(self.vol_ma5[i])
        streak_prev = int(self.streak[-2])
        is_yin = bool(self.is_yin[i])
        is_limit = (close / prev_close - 1) >= self.limit_up_threshold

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

        # ---- 信号强度评分→仓位管理（不砍信号） ----
        if self.use_signal_scoring:
            score = self._calc_signal_score(
                streak_prev, vol_ratio, yin_depth, atr_ratio, True
            )
            if score >= 80: dynamic_pct = 0.15
            elif score >= 65: dynamic_pct = 0.12
            elif score >= 50: dynamic_pct = 0.10
            else: dynamic_pct = 0.05  # 低分也入场，但轻仓
        else:
            dynamic_pct = self.entry_pct

        # ============ 直接入场（评分决定仓位） ============

        if (streak_prev >= self.min_limit_ups and not is_limit and
            is_yin and basic_ok and not self.position):
            entry_cash = self.equity * dynamic_pct
            n_shares = int(entry_cash / close / 100) * 100
            if n_shares >= 100:
                self.buy(size=n_shares)
                self._entry_price = close
                self._yin_high = high
                self._entry_bar = len(self.data) - 1
                self._add_counts = []
                return

        # ============ 持仓管理（v11: 8%止盈） ============
        if self.position:
            # 分批加仓
            if self._yin_high is not None and self._entry_bar is not None:
                bars_since_entry = len(self.data) - self._entry_bar
                if (bars_since_entry <= self.add_window_days and
                    close > self._yin_high and
                    len(self._add_counts) < self.add_split_batches and
                    volume <= vol_ma5_val * 1.0):
                    batch_pct = 0.1
                    add_cash = self.equity * batch_pct
                    add_shares = int(add_cash / close / 100) * 100
                    if add_shares >= 100:
                        self.buy(size=add_shares)
                        old_cost = self._entry_price * (self.position.size - add_shares)
                        self._entry_price = (old_cost + close * add_shares) / self.position.size
                        self._yin_high = high

            # 出场
            if self._entry_bar is not None:
                bars_held = len(self.data) - self._entry_bar
                self._trail_high = max(self._trail_high, close)
                entry_price = self._entry_price
                profit_pct = (close - entry_price) / entry_price * 100

                # ① 移动止损：最高点回撤4%清仓
                if self._trail_high > 0:
                    drawdown = (self._trail_high - close) / self._trail_high * 100
                    if drawdown >= 4.0:
                        self.position.close()
                        return

                # ② 硬止损：亏损超8%走
                if profit_pct <= -8.0:
                    self.position.close()
                    return

                # ③ 时间止损：10天出场
                if bars_held >= 10:
                    self.position.close()
