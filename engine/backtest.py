# 统一回测入口
#
# 用法:
#   from engine.backtest import run
#   result, metrics, risk = run(MaCross, data, cash=100000)

from backtesting import Backtest as _Backtest
from engine.metrics import extract_metrics
from engine.risk import check_survival_bias, check_trading_costs


def run(
    strategy_class,
    data,
    cash: float = 100000,
    commission: float = 0.0003,
    slippage: float = 0.0,
    exclusive_orders: bool = True,
    auto_save: bool = True,
    **kwargs,
):
    """统一回测入口

    Args:
        strategy_class: BaseStrategy 子类
        data: OHLCV DataFrame (DatetimeIndex, Open/High/Low/Close/Volume)
        cash: 初始资金
        commission: 佣金比例（双边），默认万三
        slippage: 滑点比例
        exclusive_orders: 是否互斥持仓（开新仓前平旧仓）

    Returns:
        (bt_result, metrics_dict, risk_warnings)
    """
    # ---- 风控前置检查 ----
    risk_warnings = {
        "survival_bias": check_survival_bias(data, strategy_class.name),
        "trading_costs": check_trading_costs(commission, slippage),
    }

    # ---- 执行回测 ----
    bt = _Backtest(
        data,
        strategy_class,
        cash=cash,
        commission=commission,
       exclusive_orders=exclusive_orders,
        finalize_trades=True,
       **kwargs,
   )
    result = bt.run()

    # ---- 提取指标 ----
    metrics = extract_metrics(result._series if hasattr(result, '_series') else result)

    # ---- 自动保存 ----
    if auto_save:
        _auto_save(result, metrics, risk_warnings, strategy_class, data, cash, commission, slippage)

    return result, metrics, risk_warnings


def run_optimize(
    strategy_class,
    data,
    cash: float = 100000,
    commission: float = 0.0003,
    maximize: str = "Sharpe Ratio",
    constraint=None,
    **kwargs,
):
    """参数优化入口

    kwargs 传参范围，如:
        run_optimize(MaCross, data, fast=range(5, 30, 5), slow=range(10, 60, 10))
    """
    bt = _Backtest(data, strategy_class, cash=cash, commission=commission)
    result = bt.optimize(maximize=maximize, constraint=constraint, **kwargs)
    return result


# ---- 自动保存到结果数据库 ----
def _auto_save(result, metrics, risk, strategy_class, data, cash, commission, slippage):
    from results.vault import save_run
    try:
        symbol = getattr(data, 'name', '') or ''
        params = {}
        for attr in dir(strategy_class):
            if attr[0].isalpha() and not attr.startswith('_'):
                val = getattr(strategy_class, attr, None)
                if isinstance(val, (int, float, str, bool)):
                    params[attr] = val
        run_id = save_run(
            strategy_name=strategy_class.name,
            metrics=metrics,
            result=result,
            risk=risk,
            params=params,
            symbol=symbol, market='A',
            cash=cash, commission=commission, slippage=slippage,
        )
    except Exception:
        pass
