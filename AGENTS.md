# 开局引导指令（每个项目、每次会话开局强制读取）

> 本文件是 Codex 每次会话自动加载的唯一保证入口。经验的存储在 SOP 文件里，但能否生效取决于开局是否被强制引导到那些文件。以下为不可跳过的开局动作。

## 开局第一步：分层读经验（动手前完成）

1. **L0 全局入口**：读 ~/.codex/skills/global-sop/SKILL.md
2. **L1 项目入口**：当前 AGENTS.md
3. **L2 项目 SOP**：读 _sop/lessons.md、_sop/archive-definition.md、_sop/project-overview.md
4. **L3 最近状态**：若任务涉及继续、归档、排障、迁移或恢复现场，读 tracking/progress-log.md
5. 读完后，用 Cognee 语义搜索检索历史相关经验：python scripts/experience_manager.py search "当前任务关键词"

## 开局降级规则

- 没有 _sop/ 不报错，不把空项目变成建 SOP 的任务
- 只读存在且与当前任务相关的经验文件
- 没读经验就动手 = 违规。经验不是“想起来才查”，而是开局固定动作

## 项目规则

- 量化交易项目，前期专注 A 股/港股/美股，后期扩展到全球期货现货
- 数据源：AKShare（主）+ Tushare（备）+ yfinance（美股研究）+ Polygon.io（美股生产）
- 回测：VectorBT（快速因子扫描）+ backtesting.py（简单策略验证）
- 实盘：Alpaca（美股 $0 起步）→ miniQMT（A 股）→ IBKR（全球多市场）
- LLM 信号：TradingAgents-CN（多智能体分析）+ SiliconFlow API
- 知识管理：Obsidian 策略笔记 + Cognee 经验索引
- 风控纪律：回测必须先过存活偏差和交易成本校验，实盘必须独立风控模块
- 全程中文汇报，不贴大段工具输出
- 写中文文件后必须检查乱码，使用 io.open(..., encoding='utf-8')

## 跨项目经验共享

本项目与 Skill插件安装 项目共享同一个 Cognee 数据库（%TEMP%\cognee_data\），
因此开局时搜索 Cognee 也能检索到插件项目里积累的经验教训。

## Obsidian 笔记归属

- 本项目所有 Obsidian 笔记统一放在 `Documents\Obsidian Vault\quant-trading\`
- `scripts/experience_manager.py index` 会按约定自动把该文件夹下的 `.md` 纳入 Cognee 索引
- 如需临时追加其他目录，使用 `--extra-path <目录>`；不想索引 Obsidian 时用 `--no-obsidian`
