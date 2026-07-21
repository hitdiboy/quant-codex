# 量化交易系统（quant-trading）

个人量化交易研究与实盘项目。前期覆盖 A 股 / 港股 / 美股策略回测与小资金实盘验证，
待策略风格稳定后再扩展到全球期货现货。

## 目录结构

- `AGENTS.md` — Codex 开局引导指令
- `_sop/` — 项目经验教训（`lessons.md` / `archive-definition.md` / `project-overview.md`）
- `tracking/progress-log.md` — 进度日志
- `scripts/` — 工具脚本（Cognee 经验管理器等）
- `research/` — 策略研究
  - `data/` 数据源模块
  - `strategies/` 策略代码
  - `notebooks/` Jupyter 分析

## 技术栈

Python 3.14+ · uv · AKShare / Tushare / yfinance / Polygon.io ·
VectorBT / backtesting.py · SiliconFlow LLM · TradingAgents-CN ·
Alpaca / miniQMT / IBKR · Obsidian + Cognee 经验索引。

## 开局流程

Codex 会自动读取 `AGENTS.md`，按 L0→L1→L2→L3 分层加载经验，然后用
`python scripts/experience_manager.py search "关键词"` 检索跨项目历史经验。
