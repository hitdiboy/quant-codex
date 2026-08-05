
# -*- coding: utf-8 -*-
"""龙首阴策略 v5 — 信号强度评分 + 动态仓位 + 板块侧重"""

from strategies._base import BaseStrategy
import numpy as np
import pandas as pd


class DragonFirstYin(BaseStrategy):
    name = "龙首阴"
    description = "连续涨停后首阴博弈第二波拉升(改5移动止损 — 2天持仓+移动止损3.5%+分批止盈5%)"
    custom_id = "C001"

    # ---- 板块限定（仅创业板/中小板/科创板，v6新增） ----
    stock_code = ""
    allowed_boards = ["中小板", "科创板"]

    @staticmethod
    def classify_board(code):
        if code.startswith("688"): return "科创板"
        if code.startswith("300"): return "创业板"
        if code.startswith("002"): return "中小板"
        return "其他"


    # ---- 核心参数（已通过板块分析+参数测试优化） ----
    min_limit_ups = 2
    max_vol_ratio = 1.5
    limit_up_threshold = 0.098
    use_fake_yin = True
    atr_ratio_limit = 0.12
    yin_depth_pct = -8.0
    stop_loss_atr = 3.0
    take_profit_atr = 3.0
    atr_period = 14
    entry_pct = 0.10
    max_hold_days = 2
    use_market_filter = True

    # ---- 加仓/等待参数 ----
    add_window_days = 5
    add_split_batches = 3
    real_yin_wait_days = 3

    # ---- 信号强度评分参数(v5新增) ----
    use_signal_scoring = True
    base_entry_pct = 0.10
    max_entry_pct = 0.15

    use_trend_filter = True  # v6+: close>MA20才入场
    params = {
        "min_limit_ups": (2, "最少连续涨停数"),
        "max_vol_ratio": (1.5, "首阴日最大量比(倍)"),
        "limit_up_threshold": (0.098, "涨停判定阈值"),
        "use_fake_yin": (True, "是否认假阴线"),
        "atr_ratio_limit": (0.12, "ATR/股价上限"),
        "stop_loss_atr": (3.0, "ATR止损倍数"),
        "take_profit_atr": (4.0, "ATR止盈倍数"),
        "atr_period": (14, "ATR周期"),
        "entry_pct": (0.10, "试探仓比例(评分版用base/max_entry_pct)"),
        "max_hold_days": (2, "最大持仓天数"),
        "use_market_filter": (True, "是否启用大盘状态过滤"),
        "yin_depth_pct": (-8.0, "首阴最深跌幅%(相对上个涨停收盘)"),
        "add_window_days": (5, "加仓窗口期(天)"),
        "add_split_batches": (3, "加仓分批次数"),
        "real_yin_wait_days": (3, "真阴等待反包天数"),
        "use_signal_scoring": (True, "启用信号强度评分"),
        "base_entry_pct": (0.10, "最低入场比例(评分0分时)"),
        "stock_code": ("", "股票代码(用于板块判定)"),
        "allowed_boards": (["中小板", "科创板"], "允许交易的板块列表"),
        "use_trend_filter": (True, "是否启用趋势过滤(close>MA20)"),
        "max_entry_pct": (0.15, "最高入场比例(评分100分时)"),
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

        # ---- board dynamic params (v6+) ----
        if self.stock_code:
            prefix = self.stock_code[:3]
            if prefix == "688":
                # 科创板宽松版: 涨跌幅20%·1连板·缩量2.0·ATR0.15·止损2.5
                self.limit_up_threshold = 0.198
                self.atr_ratio_limit = 0.15
                self.stop_loss_atr = 2.5
                self.take_profit_atr = 4.0
                self.yin_depth_pct = -12.0
                self.real_yin_wait_days = 2
                self.min_limit_ups = 1
            # 创业板已移除(v7)
            # 中小板(002)保持默认值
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

        # 20日均线
        self.ma20 = self.I(
            lambda: pd.Series(close).rolling(20).mean().values,
            name="MA20"
        )

        # 状态变量
        self._yin_high = None
        self._entry_bar = None
        self._add_counts = []
        self._real_yin_signal = None
        self._trail_high = 0.0
        self._partial_out = False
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


        # 趋势过滤(v6+): 收盘价>MA20才入场
        trend_ok = True
        if self.use_trend_filter and hasattr(self, "ma20"):
            ma20_val = float(self.ma20[i])
            trend_ok = close > ma20_val

        basic_ok = not_limit_down and vol_ok and atr_ok and depth_ok and trend_ok

        # ---- 信号强度评分 ----
        if self.use_signal_scoring:
            score = self._calc_signal_score(
                streak_prev, vol_ratio, yin_depth, atr_ratio, market_ok
            )
            # 评分→动态仓位比例
            # 评分分段映射(旧线性: pct_range = self.max_entry_pct - self.base_entry_pct)
            # segmented mapping
            if score < 50: dynamic_pct = 0.0
            elif score < 65: dynamic_pct = 0.10
            elif score < 80: dynamic_pct = 0.12
            else: dynamic_pct = 0.15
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
                        self.buy(size=n_shares)
                        self._entry_price = float(self.data.Close[-1])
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
                self.buy(size=n_shares)
                self._entry_price = float(self.data.Close[-1])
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
                        # 加仓时更新持仓均价
                        old_cost = self._entry_price * (self.position.size - add_shares)
                        self._entry_price = (old_cost + float(self.data.Close[-1]) * add_shares) / self.position.size
                        self._yin_high = high

            # ========== 移动止损出场管理（重构版） ==========
            if self._entry_bar is not None:
                bars_held = len(self.data) - self._entry_bar
                self._trail_high = max(self._trail_high, close)
                entry_price = self._entry_price
                profit_pct = (close - entry_price) / entry_price * 100

                # ① 分批止盈：盈利≥5%时出一半锁定利润
                if profit_pct >= 5.0 and not self._partial_out and self.position.size >= 200:
                    self.sell(size=self.position.size // 2)
                    self._partial_out = True

                # ② 移动止损：从最高点回撤3.5%则清仓（已出半仓时缩紧到2.5%）
                dd_limit = 2.5 if self._partial_out else 3.5
                if self._trail_high > 0:
                    drawdown = (self._trail_high - close) / self._trail_high * 100
                    if drawdown >= dd_limit:
                        self.position.close()
                        return

                # ③ 硬止损：亏损超过7%直接走
                if profit_pct <= -7.0:
                    self.position.close()
                    return

                # ④ 时间止损：持仓超过2天强制出场
                if bars_held >= 2:
                    if self._partial_out and bars_held < 3:
                        pass
                    else:
                        self.position.close()
                        return



