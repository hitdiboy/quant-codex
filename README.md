# 量化交易系统（quant-codex）

个人量化交易研究与实盘项目。前期覆盖 A 股 / 港股 / 美股策略回测与小资金实盘验证，
待策略风格稳定后再扩展到全球期货现货。

## 目录结构

- `AGENTS.md`——Codex 开局引导指令
- `SOP.md`——项目核心规则（三层架构：信条→流程→附录）
- `_sop/`——项目经验教训（活跃经验 + 历史档案）
  - `_sop/lessons.md`——活跃经验
  - `_sop/archive/`——历史归档（含废弃脚本）
- `tracking/progress-log.md`——进度日志
- `research/`——策略研究
  - `data/`——数据源模块
  - `strategies/`——策略代码
  - `notebooks/`——Jupyter 分析

## 技术栈

Python 3.14+ · uv · AKShare / Tushare / yfinance / Polygon.io ·
VectorBT / backtesting.py · SiliconFlow LLM · TradingAgents-CN ·
Alpaca / miniQMT / IBKR · Obsidian 策略笔记。

## 开局流程

Codex 会自动读取 `AGENTS.md`，按开局清单加载经验后进入任务。
