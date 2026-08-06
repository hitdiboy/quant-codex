# 全链路策略筛选流水线 v2 — 34策略 x 5参数组
import sys, os, time, warnings
sys.stdout.reconfigure(encoding="utf-8")
# --- 本地 Parquet 缓存路径设置 ---
for _k in list(os.environ.keys()):
    if '_proxy' in _k.lower() or _k.lower() == 'no_proxy':
        os.environ.pop(_k, None)
os.environ.setdefault('QUANT_CACHE_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'cache'))
# ---
import pandas as pd
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ['TQDM_DISABLE'] = '1'

print("=" * 60)
print("  量化策略全链路筛选流水线 v2 (34策略)")
print("=" * 60)
start = time.time()

# 1. 获取数据
from data.fetch.unified import fetch
print("\n[1/5] 数据获取")
test_symbols = [
    {"code": "600519", "market": "A"},
    {"code": "000858", "market": "A"},
    {"code": "000001", "market": "A"},
    {"code": "300750", "market": "A"},
    {"code": "002594", "market": "A"},
    {"code": "510300", "market": "A"},
    {"code": "588000", "market": "A"},
    # 科创板
    {"code": "688981", "market": "A"},
    {"code": "688111", "market": "A"},
    {"code": "688012", "market": "A"},
    {"code": "688008", "market": "A"},
    {"code": "688169", "market": "A"},
    {"code": "688036", "market": "A"},
    {"code": "688126", "market": "A"},
    {"code": "SPY", "market": "US"},
    {"code": "QQQ", "market": "US"},
    {"code": "AAPL", "market": "US"},
    {"code": "MSFT", "market": "US"},
    {"code": "VTI", "market": "US"},
]
market_map = {s["code"]: s["market"] for s in test_symbols}
all_data = {}
cutoff_date = pd.Timestamp.today() - pd.DateOffset(years=2)
for s in test_symbols:
    df = fetch(s["code"], market=s["market"])
    df = df[df.index >= cutoff_date]
    all_data[s["code"]] = df
    print(f"  {s['code']}({s['market']}): {len(df)} 行")

# 2. 策略自动注册
from strategies.factory import StrategyFactory, StrategyVariant
from strategies import __all_strategies__
from config.strategy_grids import GRIDS
print("\n[2/5] 策略自动注册")
factory = StrategyFactory()
for sc in __all_strategies__:
    factory.register(sc)
print(f"  已注册 {len(factory.registered())} 个策略")
for sc in __all_strategies__:
    n = sc.name if hasattr(sc, "name") else sc.__name__
    print(f"    {n}")

# 3. 参数网格展开
print("\n[3/5] 参数网格展开 (34策略 x 5参数组)")
all_variants = []
for sc in __all_strategies__:
    n = sc.name if hasattr(sc, "name") else sc.__name__
    grids = GRIDS.get(n, [{}])
    for p in grids:
        all_variants.append(StrategyVariant(strategy_class=sc, params=p))
print(f"  展开 {len(all_variants)} 个策略变体")

# 4. 批量回测
from engine.batch import run_batch
print("\n[4/5] 批量回测")
total_success = 0
total_failed = 0
for symbol_name, df in all_data.items():
    print(f"\n── {symbol_name} ({len(df)} 行) ──")
    def make_getter(sym):
        return lambda **_: all_data.get(sym)
    t0 = time.time()
    report = run_batch(all_variants, make_getter(symbol_name),
                       cash=100000, commission=0.0003, tag=symbol_name)
    elapsed_sym = round(time.time() - t0, 1)
    print(f"  成功: {report['success']}  失败: {report['failed']}  ({elapsed_sym}s)")

    # 5. 入库
    from results.vault import save_run
    saved = 0
    for o in report["results"]:
        if o["status"] != "success":
            continue
        try:
            save_run(o["variant_name"], o["metrics"], o["result"],
                     o["risk"], symbol=symbol_name, market=market_map.get(symbol_name, ""))
            saved += 1
        except Exception:
            pass
    print(f"  入库: {saved}/{report['success']}")
    total_success += report["success"]
    total_failed += report["failed"]

elapsed = round(time.time() - start, 1)
print(f"\n{'=' * 60}")
print(f"  全链路流水线完成 | 策略: {len(__all_strategies__)} | 变体: {len(all_variants)} | 标的: {len(all_data)}")
print(f"  成功: ~{total_success} | 失败: {total_failed} | 总耗时: {elapsed}s")
print(f"{'=' * 60}")
