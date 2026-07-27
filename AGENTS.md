# AGENTS.md——开局引导

## 项目定位

量化交易项目。前期专注A股/港股/美股策略回测与小资金实盘验证，待策略稳定后扩展到全球期货现货。

## 开局清单

1. 读本文件`AGENTS.md`（唯一必读文件）。
2. 确定当前任务类型（研究/回测/修改/排障/归档/查询）。
3. 按需查规则：`rg "关键词" SOP.md`。
4. 按需查历史经验：`rg "关键词" _sop/lessons.md`或`rg "关键词" _sop/archive/`。
5. 遵守执行纪律（见SOP.md流程6）。

## 项目规则

- 数据源：AKShare（主）+ Tushare（备）+ yfinance（美股研究）+ Polygon.io（美股生产）
- 回测：VectorBT（快速因子扫描）+ backtesting.py（简单策略验证）
- 实盘：Alpaca（美股）→ miniQMT（A股）→ IBKR（全球多市场）
- LLM信号：TradingAgents-CN（多智能体分析）+ SiliconFlow API
- 知识管理：Obsidian策略笔记
- 风控纪律：回测必须先过存活偏差和交易成本校验，实盘必须独立风控模块
- 写中文文件后必须回读校验乱码（`Select-String -Pattern '\?\?'`）
- 全程中文汇报，不贴大段工具输出

## 详细规则

所有核心信条、操作流程和技术附录见`SOP.md`（项目根目录）。

## 路径约定

- 项目工作根目录：`C:\Users\Administrator\Codex-Workspace\quant-codex\`
- Obsidian笔记：`Documents\Obsidian Vault\quant-trading\`
- 全局SOP：`C:\Users\Administrator\.codex\skills\global-sop\`
