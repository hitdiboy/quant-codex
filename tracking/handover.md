# 交接文档 - 量化交易项目
# 最后更新: 2026-08-05

## 当前活跃状态

- 阶段: 全链路流水线 v2 跑通 + Alpha191 因子引擎就绪
- 缓存: 5111只A股，全部最新到 2026-08-03
- 回测: 2040次全部成功，0失败，总耗时455秒
- DB: 3558条回测记录（DuckDB）
- 策略: 34个（含双均线/MACD/海龟/RSI/布林带/动量等）
- 标的: 12个（7A股+5美股）
- Alpha191: 191个因子公式已全部实现并集成到项目
- 模拟增强: engine/costs.py（交易成本）、engine/sim_rules.py（T+1/涨跌停/部分成交）

## 最近活跃断点

2026-08-05:
  Done:
    - 新增 engine/costs.py（佣金/印花税/过户费/滑点计算）
    - 新增 engine/sim_rules.py（T+1跟踪/涨跌停限制/部分成交模拟）
    - 重构 engine/backtest.py 集成 sim_config 参数
    - 适配 engine/batch.py 传递新参数
  Pending:
    - 模拟跟踪启动（paper_trading/monitor.py + tracker.py）
    - 定时自动化流水线
    - 实盘接入

## 快速启动

cd quant-codex && python _run_weekly.py              # 全链路回测
cd quant-codex && python engine/factors/alpha191/run_alpha191.py  # Alpha191 因子计算
cd quant-codex && python paper_trading/monitor.py    # 策略监控
cd quant-codex && python paper_trading/tracker.py    # 模拟跟踪报告
