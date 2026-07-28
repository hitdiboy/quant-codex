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
