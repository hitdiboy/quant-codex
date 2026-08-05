# strategies - 全部34个策略统一注册
# 第35个: 龙首阴策略 (DragonFirstYin)

from .custom import __all_custom__
from .custom.strategy_001_dragon_first_yin import DragonFirstYin

from .ma_cross import MaCross
from .bollinger import BollingerBreakout
from .rsi_reversal import RsiReversal
from .momentum import Momentum
from .dual_momentum import DualMomentum
from .volatility_breakout import VolatilityBreakout
from .ml_selection import MLSelection
from .grid_trading import GridTrading
from .turtle_trading import TurtleTrading
from .channel_breakout import ChannelBreakout
from .bollinger_reversion import BollingerReversion
from .macd_strategy import MACDStrategy
from .triple_ma import TripleMA
from .mean_reversion import MeanReversion
from .adaptive_ma import AdaptiveMA
from .super_trend import SuperTrend
from .donchian import DonchianBreakout
from .wma_cross import WmaCross
from .rsi_ob_os import RSIOverbought
from .kdj import KDJStrategy
from .zscore_reversion import ZScoreReversion
from .volume_breakout import VolumeBreakout
from .obv_momentum import OBVMomentum
from .atr_trailing import ATRTrailing
from .keltner import KeltnerChannel
from .turtle_ma_filter import TurtleMAFilter
from .multi_time_momentum import MultiTimeMomentum
from .linear_reg_channel import LinearRegChannel
from .macd_rsi import MACDRSI
from .price_channel import PriceChannel
from .parabolic_sar import ParabolicSAR
from .triple_screen import TripleScreen
from .momentum_breakout import MomentumBreakout
from .vwap_strategy import VWAPStrategy

__all__ = __all_strategies__ = [MaCross, BollingerBreakout, RsiReversal, Momentum, DualMomentum, VolatilityBreakout, MLSelection, GridTrading, TurtleTrading, ChannelBreakout, BollingerReversion, MACDStrategy, TripleMA, MeanReversion, AdaptiveMA, SuperTrend, DonchianBreakout, WmaCross, RSIOverbought, KDJStrategy, ZScoreReversion, VolumeBreakout, OBVMomentum, ATRTrailing, KeltnerChannel, TurtleMAFilter, MultiTimeMomentum, LinearRegChannel, MACDRSI, PriceChannel, ParabolicSAR, TripleScreen, MomentumBreakout, VWAPStrategy] + __all_custom__
