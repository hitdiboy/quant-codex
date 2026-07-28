# AGENTS.md——开局引导

## 项目定位

针对A股、美股、港股的全流程量化交易系统，覆盖个股与ETF。

核心链条：测试研发优化迭代选股策略（几十个甚至更多并行） → 分析无数种影响因子 → 筛选符合基本要求的策略 → 设计买卖点与持仓策略 → 持续模拟跟踪 → 迭代成熟的完整机制小金额接入实盘验证 → 最终实现全流程自动化、可持续稳定盈利的量化交易系统。

前期聚焦策略回测与小资金实盘验证，待策略稳定后扩展到全球期货现货。

## 开局清单

1. 读本文件`AGENTS.md`（唯一必读文件）。
2. **读工具地图**：读`_sop/tool-map.md`（量化项目所有已安装工具/引擎/库的索引，含整合链路）。
3. 确定当前任务类型（研究/回测/修改/排障/归档/查询）。
4. 按需查规则：`rg "关键词" SOP.md`。
5. 按需查历史经验：`rg "关键词" _sop/lessons.md`或`rg "关键词" _sop/archive/`。
6. 遵守执行纪律（见SOP.md流程6）。
7. **一轮即过**：以上6步最多执行一轮。不因"查得不够"回头重查。缺少的上下文在执行中发现时再按需补充，不在开局阶段穷尽。

## 项目规则

### 核心能力（来自插件项目的工具）
- **回测引擎**：khQuant（_pkg_khquant/）、TradingAgents（_pkg_tradingagents/）、qlib（已pip）
- **ML模型**：LightGBM + XGBoost（已pip）
- **数据工具**：luopan（skill）、uzi-skill（skill）、Agent-Reach（skill）
- **Codex增强**：codegraph（代码图）、cocoloop（skill管理）、agency-agents（35个Agent角色）
- 完整索引见`_sop/tool-map.md`

### 项目自身规则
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
