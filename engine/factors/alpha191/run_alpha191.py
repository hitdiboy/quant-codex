"""Alpha191 因子计算入口 — 集成到本项目的本地缓存数据管线。

用法:
  from engine.factors.alpha191.run_alpha191 import compute_factors
  factors = compute_factors(codes=['600519','000858'])
  # 返回: { 'alpha_001': DataFrame, ... 'alpha_191': DataFrame }
"""

import os, time, glob
import pandas as pd
import numpy as np

from engine.factors.alpha191.alpha191_formulas import Alpha191Engine
from engine.factors.alpha191.alpha_compute import compute_alpha_methods

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(THIS_DIR, '..', '..', '..', 'data', 'cache')
PROJ_ROOT = os.path.join(THIS_DIR, '..', '..', '..')


def build_matrices(codes=None, cache_dir=CACHE_DIR):
    """从本地 parquet 缓存构建 date x symbol 矩阵。

    返回 { 'open': DataFrame, 'high': DataFrame, 'low': DataFrame,
           'close': DataFrame, 'volume': DataFrame, 'vwap': DataFrame }
    """
    if not os.path.isdir(cache_dir):
        raise FileNotFoundError(f'缓存目录不存在: {cache_dir}')

    files = glob.glob(os.path.join(cache_dir, '*.parquet'))
    stock_files = [f for f in files if not os.path.basename(f).startswith('^')]

    if codes is None:
        codes = sorted([os.path.basename(f)[:-8] for f in stock_files])
    else:
        codes = [c.replace('.SZ', '').replace('.SH', '') for c in codes]

    print(f'读 {len(codes)} 只股票...', flush=True)
    t0 = time.time()

    data_list = []
    for i, code in enumerate(codes):
        fp = os.path.join(cache_dir, code + '.parquet')
        if not os.path.exists(fp):
            continue
        try:
            df = pd.read_parquet(fp)
            df['code'] = code
            data_list.append(df)
        except:
            pass
        if (i+1) % 1000 == 0:
            print(f'  已读 {i+1}/{len(codes)}...', flush=True)

    all_data = pd.concat(data_list, ignore_index=True)
    all_data['trade_date'] = pd.to_datetime(all_data['trade_date'])
    all_data = all_data.sort_values(['trade_date', 'code']).reset_index(drop=True)

    print(f'数据总量 {len(all_data)} 行, 耗时 {time.time()-t0:.1f}s', flush=True)

    t0 = time.time()
    matrices = {}
    for col in ['open', 'high', 'low', 'close', 'volume', 'amount']:
        if col in all_data.columns:
            matrices[col] = all_data.pivot_table(index='trade_date', columns='code', values=col, aggfunc='first')

    if 'amount' in matrices:
        matrices['vwap'] = matrices['amount'] / matrices['volume'].replace(0, np.nan)

    shape = matrices.get('close', matrices.get('open')).shape if matrices else (0,0)
    print(f'矩阵构建完成: {len(matrices)} 个, {shape}, 耗时 {time.time()-t0:.1f}s', flush=True)

    return matrices


def compute_factors(codes=None, n_stocks=200, cache_dir=CACHE_DIR, n_jobs=None):
    """计算 Alpha191 全部 191 个因子。

    参数:
        codes: 股票代码列表, None时取全部
        n_stocks: 限制股票数量(仅codes=None时生效)
        n_jobs: 并行数, None=自动

    返回: { 'alpha_001': DataFrame, ..., 'alpha_191': DataFrame }
          每个 DataFrame: index=trade_date, columns=code
    """
    t_start = time.time()

    if codes is not None:
        matrices = build_matrices(codes=codes, cache_dir=cache_dir)
    else:
        matrices = build_matrices(cache_dir=cache_dir)
        if matrices.get('close') is not None and matrices['close'].shape[1] > n_stocks:
            cols = sorted(matrices['close'].columns)[:n_stocks]
            for k in matrices:
                matrices[k] = matrices[k][cols]
            print(f'限制为前 {n_stocks} 只股票', flush=True)

    print('初始化 Alpha191Engine...', flush=True)
    engine = Alpha191Engine(matrices)

    names = [m for m in dir(Alpha191Engine) if m.startswith('alpha') and callable(getattr(Alpha191Engine, m))]
    print(f'发现 {len(names)} 个因子公式', flush=True)

    def method_getter(name):
        return lambda: getattr(engine, name)()

    print(f"开始计算因子 (并行 {n_jobs or 'auto'} 线程)", flush=True)
    t0 = time.time()
    results = compute_alpha_methods(names=names, method_getter=method_getter, n_jobs=n_jobs, show_progress=True, label='Alpha191')
    t1 = time.time()

    success = sum(1 for v in results.values() if v is not None)
    failed = sum(1 for v in results.values() if v is None)
    print(f'因子计算完成: {success} 成功, {failed} 失败, 耗时 {t1-t0:.1f}s', flush=True)
    print(f'总耗时: {time.time()-t_start:.1f}s', flush=True)

    return results


if __name__ == '__main__':
    results = compute_factors(n_stocks=50)
    print()
    for i, (name, df) in enumerate(sorted(results.items())):
        if df is None:
            print(f'  {name}: None (跳过)')
            continue
        print(f'  {name}: {df.shape}, 非空 {df.notna().sum().sum()}')
        if i >= 8:
            break
    print(f'  ... 共 {len(results)} 个因子')
