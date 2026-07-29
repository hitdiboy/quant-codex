# AGENTS.md — 项目特有信息

> 本文件只含本项目特有信息。规则在全局 SOP，开局流程在全局 AGENTS.md。

## 项目定位
针对 A 股、美股、港股的全流程量化交易系统，覆盖个股与 ETF。
核心链条：策略研发→回测→选优→买卖点设计→持仓设计→模拟跟踪→实盘验证→全流程自动化。
前期聚焦策略回测与小资金实盘验证，扩展到全球期货现货。

## 项目特有约定
- 数据源：AKShare（主）、Tushare（备）、yfinance（美股研究）、Polygon.io（美股生产）
- 回测：VectorBT（快速因子扫描）、backtesting.py（简单策略验证）
- 实盘：Alpaca（美股）→ miniQMT（A股）→ IBKR（全球）
- LLM 信号：TradingAgents-CN（多 Agent 分析）+ SiliconFlow API
- 风控：回测必须先过存活偏差与交易成本校验，实盘必须独立风控模块
- 知识管理：Obsidian 笔记统一归到 quant-trading/

## 从插件项目继承的工具（已安装，无需重复安装）
详见 _sop/tool-map.md

## 路径约定
- 项目工作根目录：C:\Users\Administrator\Codex-Workspace\quant-codex\
- Obsidian 笔记：Documents\Obsidian Vault\quant-trading\
- 全局 SOP：C:\Users\Administrator\.codex\skills\global-sop\
