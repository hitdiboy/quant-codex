# 风控校验模块
#
# 回测前/后必做的几个校验

import pandas as _pd


def check_survival_bias(data: _pd.DataFrame, label: str = "") -> list:
    """存活偏差检查

    如果数据只包含当前仍存活的标的，回测结果会偏乐观。
    当前仅做占位，后续补充退市/停牌数据校验。
    """
    warnings = []
    if data.empty:
        warnings.append(f"[{label or '未知'}] 数据为空，无法校验")
    return warnings


def check_trading_costs(
    commission: float,
    slippage: float = 0.0,
    num_trades: int = 0,
    label: str = "",
) -> list:
    """交易成本校验

    验证回测是否合理计入了交易成本。
    """
    warnings = []
    if commission <= 0:
        warnings.append(f"[{label or '未知'}] 佣金为0，回测偏乐观")
    if slippage <= 0 and num_trades > 100:
        warnings.append(f"[{label or '未知'}] 滑点未设置，高频策略回测不可靠")
    return warnings


def check_position_concentration(
    weights: dict,
    max_single: float = 0.2,
    label: str = "",
) -> list:
    """持仓集中度检查"""
    warnings = []
    for symbol, w in weights.items():
        if w > max_single:
            warnings.append(f"[{label or '未知'}] {symbol} 占比 {w:.1%}，超过上限 {max_single:.0%}")
    return warnings
