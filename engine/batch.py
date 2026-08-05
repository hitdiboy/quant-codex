"""批量回测驱动器 — 批次执行 + 自动入库 + 汇总报告"""
import time as _time
from typing import Any, Callable, Dict, List


def run_batch(variants, data_getter: Callable, cash=100000, commission=0.0003, slippage=0.0, sim_config=None, tag="") -> Dict:
    """运行一批策略变体"""
    from engine.backtest import run as _run_single

    start_ts = _time.time()
    outcomes = []

    for i, variant in enumerate(variants):
        outcome = {"variant_name": variant.variant_name, "params": dict(variant.params), "index": i}
        try:
            symbol = getattr(variant, "symbol", "")
            start_date = getattr(variant, "start", "20200101")
            end_date = getattr(variant, "end", "")

            data = data_getter(symbol=symbol, start=start_date, end=end_date)
            if data is None or len(data) < 50:
                outcome["status"] = "skipped"
                outcome["error"] = f"数据不足({len(data) if data is not None else 0}行)"
                outcomes.append(outcome)
                continue

            cls = variant.strategy_class
            for k, v in variant.params.items():
                setattr(cls, k, v)

            result, metrics, risk = _run_single(cls, data, cash=cash, commission=commission, slippage=slippage, sim_config=sim_config, auto_save=False)

            outcome["status"] = "success"
            outcome["return_pct"] = metrics.get("\u5e74\u5316\u6536\u76ca\u7387%", 0)
            outcome["sharpe_ratio"] = metrics.get("\u590f\u666e\u6bd4\u7387", 0)
            outcome["max_drawdown_pct"] = metrics.get("\u6700\u5927\u56de\u64a4%", 0)
            outcome["num_trades"] = metrics.get("\u4ea4\u6613\u6b21\u6570", 0)
            outcome["metrics"] = metrics
            outcome["result"] = result
            outcome["risk"] = risk

        except Exception as e:
            outcome["status"] = "failed"
            outcome["error"] = str(e)

        outcomes.append(outcome)

    elapsed = _time.time() - start_ts

    return {
        "total": len(variants),
        "success": sum(1 for o in outcomes if o.get("status") == "success"),
        "failed": sum(1 for o in outcomes if o.get("status") == "failed"),
        "results": outcomes,
        "elapsed_sec": round(elapsed, 2),
        "tag": tag,
    }


def print_report(report: Dict):
    """打印批次回测报告"""
    print(f"===== \u6279\u6b21\u62a5\u544a [{report.get('tag', '')}] =====")
    print(f"  \u603b\u6570: {report['total']}  |  \u6210\u529f: {report['success']}  |  \u5931\u8d25: {report['failed']}")
    print(f"  \u8017\u65f6: {report['elapsed_sec']}s")
    print()

    ok = [o for o in report["results"] if o.get("status") == "success"]
    ok.sort(key=lambda x: x.get("sharpe_ratio", 0), reverse=True)

    print(f"--- \u6210\u529f Top10 (\u590f\u666e\u964d\u5e8f) ---")
    print(f"  {'\u53d8\u4f53':40s} {'\u5e74\u5316%':>8s} {'\u590f\u666e':>8s} {'\u56de\u64a4%':>8s} {'\u4ea4\u6613':>6s}")
    print(f"  {'-'*40} {'-'*8} {'-'*8} {'-'*8} {'-'*6}")
    for o in ok[:10]:
        n = o["variant_name"][:38]
        r = o.get("return_pct", 0)
        s = o.get("sharpe_ratio", 0)
        d = o.get("max_drawdown_pct", 0)
        t = o.get("num_trades", 0)
        print(f"  {n:40s} {r:>8.2f} {s:>8.3f} {d:>8.2f} {t:>6d}")

    if report["failed"] > 0:
        print(f"\n--- \u5931\u8d25\u9879 ---")
        for o in report["results"]:
            if o.get("status") == "failed":
                print(f"  [FAIL] {o['variant_name']}: {o.get('error', '\u672a\u77e5')}")
