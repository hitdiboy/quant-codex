---
name: tool-map
description: 量化项目工具地图 - 本项目的所有工具/引擎/库索引
source: 插件技能安装项目 _sop/tool-map.md（主索引）
---

# 量化项目工具地图

> 量化项目可用的所有工具、引擎、库索引。
> 主索引在 C:\Users\Administrator\Codex-Workspace\插件技能安装\_sop\tool-map.md，
> 本文件是精简版，只保留量化项目直接相关的条目。
> 最后更新：2026-07-28

---

## 一、已安装的 Python 包

| 包名 | 版本 | 用途 | 导入验证 |
|------|------|------|---------|
| lightgbm | 4.7.0 | 梯度提升框架，因子重要性排序 + 选股模型 | 通过 |
| xgboost | 3.3.0 | 梯度提升框架，与 LightGBM 互补对比 | 通过 |
| qlib | 0.0.2.dev20 | 微软 AI 量化：因子挖掘→模型训练→回测 | 通过 |
| requests | 2.34.2 | HTTP 请求库 | 通过 |
| seaborn | 0.13.2 | 统计数据可视化 | 通过 |

## 二、已部署的 Codex Skills

| Skill | 位置 | 用途 |
|-------|------|------|
| khquant | ~/.codex/skills/khquant/ | khQuant 引擎 AI 控制层（自然语言驱动 kh 命令） |
| luopan | ~/.codex/skills/luopan/ | A股数据工具 |
| uzi-skill | ~/.codex/skills/uzi-skill/ | A股/港股/美股分析（深度研究、龙虎榜、杀猪盘检测） |

## 三、已克隆的代码仓库（_pkg_* 目录）

每个仓库完整克隆到 quant-codex/ 根目录下对应的 _pkg_* 文件夹。
核心包已 pip 注册，完整依赖安装需要分批进行。

| 仓库 | 目录 | 规模 | 依赖状态 | 启动方式 |
|------|------|------|---------|---------|
| weihong-su/khQuant | _pkg_khquant/ | ~50MB | 核心已注册，完整依赖待补 | pip install -e . --no-deps 已执行 |
| TauricResearch/TradingAgents | _pkg_tradingagents/ | ~150MB | 完整安装 | pip install -e . 已执行 |
| OpenByteInc/QuantDinger | _pkg_quantdinger/ | ~500MB | 未安装 | 需 pip install -r backend_api_python/requirements.txt |
| virattt/ai-hedge-fund | _pkg_ai_hedge_fund/ | ~50MB | 未安装 | poetry 项目，需 pip install . 或 poetry install |
| ZhuLinsen/daily_stock_analysis | _pkg_daily_stock/ | ~100MB | 未安装 | 需安装 requirements.txt |
| exo-explore/exo | _pkg_exo/ | ~150MB | 未安装 | 大型项目，需 Docker |

## 四、工具整合链路

`	ext
数据获取层:
  khQuant / akshare / tushare -> A股数据
  yfinance                    -> 美股研究
  TradingAgents (情绪分析)    -> 市场新闻/情绪数据

策略研发层:
  qlib (ML因子挖掘) -> LightGBM/XGBoost (因子排序) -> backtesting.py / khQuant (回测)
  TradingAgents (多Agent分析) -> 多空辩论 -> 信号融合
  ai-hedge-fund -> 多策略组合参考
  uzi-skill -> 个股深度分析、龙虎榜、估值建模

实盘执行层:
  Alpaca (美股) -> miniQMT (A股) -> IBKR (全球多市场)

监控分析层:
  Agent-Reach -> 市场情绪/新闻监控 (通过插件项目调用)
  luopan -> A股数据查询
`

## 五、工具使用速查

### khQuant 引擎
- 位置: _pkg_khquant/
- 启动: cd _pkg_khquant && python GUIkhQuant.py
- CLI: kh <命令>（需完整安装依赖后生效）

### TradingAgents
- 位置: _pkg_tradingagents/
- 启动: cd _pkg_tradingagents && python main.py
- 配置: 复制 .env.example 为 .env，填入 LLM API Key

### qlib
- 已 pip 安装，直接 import qlib
- 数据初始化: python -m qlib.run.get_data

### LightGBM / XGBoost
- 已 pip 安装，直接 import lightgbm / import xgboost
- 用于因子重要性排序和选股模型训练

---

*主索引更新后，本文件应同步更新。*


## 五、模拟交易层（paper_trading/）

| 文件 | 类 | 用途 |
|------|----|------|
| __init__.py | — | 导出 PaperSimulator, PerformanceReporter |
| simulator.py | PaperSimulator | 虚拟持仓引擎：现金管理、仓位跟踪、交易流水、权益曲线记录 |
| reporter.py | PerformanceReporter | 报告生成：纯文本报告、权益曲线 DataFrame |
| monitor.py | StrategyMonitor | 策略监控：Top10每日对比，参数解析自动提取 |

## 六、全链路流水线

```text
数据获取 (akshare / yfinance / 模拟)
    ↓
策略工厂展开 (strategies/factory.py)
    14个策略 × 参数网格 → N 个变体
    ↓
批量回测 (engine/batch.py → engine/backtest.py)
    每个变体独立回测 → 绩效指标
    ↓
结果入库 (results/vault.py)
    DuckDB 持久化（23列指标）
    ↓
筛选排名 (engine/screener.py)
    screen() — 硬门槛过滤 | rank() — 综合评分加权排序
    ↓
实时监控 (paper_trading/monitor.py)
    每日 Top10 策略新旧回测对比 → 退化/提升预警
    ↓
模拟跟踪 (paper_trading/simulator.py)
    候选策略进入模拟交易 → 权益曲线 → 实盘决策依据
```

## 七、插件项目工具整合链路

以下 11 个工具来自插件项目（C:\Users\Administrator\Codex-Workspace\插件技能安装），已为量化项目就绪：

| # | 工具 | 来源项目 | 量化项目整合方式 |
|---|------|---------|----------------|
| 1 | cocoloop | 插件 P0 | 安装/更新量化 Skill |
| 2 | codegraph | 插件 P0 | 分析项目代码调用关系图 |
| 3 | agency-agents | 插件 P0 | 调用数据分析Agent等处理回测结果 |
| 4 | Agent-Reach | 插件 P0 | 联网搜索最新因子研究/市场新闻 |
| 5 | last30days | 插件 P0 | 调研近30天热门策略/框架 |
| 6 | uv | 插件 P0 | 替代 pip 快速安装大型依赖 |
| 7 | markitdown | 插件 P0 | PDF/DOCX 研报转 Markdown |
| 8 | clawhub CLI | 插件 P0 | Git 工作流辅助 |
| 9 | karpathy-skills | 插件 P0 | 量化代码编写风格约束（自动生效） |
| 10 | caveman | 插件 P0 | 高频交互时减少输出 token |
| 11 | khquant-skill | 插件 P1 | 自然语言驱动 khQuant 引擎（需先装引擎） |

## 八、目录结构总览（截至2026-07-28）

```
quant-codex/
├── strategies/       15 个策略（基类+工厂+14实现）
├── engine/           回测引擎（backtest/metrics/risk/batch/screener）
├── results/          DuckDB 结果库（vault/query）
├── paper_trading/    模拟交易层（simulator/reporter/monitor）
├── data/fetch/       数据获取层（akshare/模拟）
├── data/factors/     因子计算（technical/pipeline）
├── config/           标的配置（symbols.py）
├── _sop/             SOP 体系（tool-map/lessons/archive）
├── tracking/         进度日志 + 交接文档
└── _run_weekly.py    全链路流水线入口
```