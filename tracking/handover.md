# 交接文档 - 量化交易项目
# 最后更新: 2026-08-04

## 当前活跃状态

- 阶段: 全链路流水线 v2 跑通 + Alpha191 因子引擎就绪
- 缓存: 5111只A股，全部最新到 2026-08-03
- 回测: 2040次全部成功，0失败，总耗时455秒
- DB: 3558条回测记录
- 策略: 34个（含双均线/MACD/海龟/RSI/布林带/动量等）
- 标的: 12个（7A股+5美股）
- Alpha191: 191个因子公式已全部实现并集成到项目

## 最近活跃断点

2026-08-04:
  Done:
    - 确认 Alpha191 191个因子已全部实现于 engine/factors/alpha191/
    - 验证 Alpha191Engine 类包含 alpha001 ~ alpha191 全部方法
    - 确认 compute_factors() 入口可直连本地 parquet 缓存计算因子
  Pending: 分析达标策略、模拟跟踪、定时自动化、实盘接入

## 快速启动

cd quant-codex && python _run_weekly.py              # 全链路回测
cd quant-codex && python engine/factors/alpha191/run_alpha191.py  # Alpha191 因子计算
cd quant-codex && python paper_trading/monitor.py    # 策略监控
cd quant-codex && python paper_trading/tracker.py    # 模拟跟踪报告
