# 量化交易系统项目概览

## 项目定位
从 A 股/港股/美股起步，建立个人量化交易系统。先做策略研究回测验证，再小资金实盘测试，
待策略风格成熟后扩展到全球期货现货量化交易。

## 项目阶段

### 第一阶段：研究验证（0-3 个月）
- 建立多市场数据管道（AKShare + yfinance + Polygon.io）
- 跑通回测框架（VectorBT + backtesting.py）
- 验证 2-3 个基础策略

### 第二阶段：LLM 信号增强（3-6 个月）
- 部署 TradingAgents-CN 多智能体分析框架
- 接入 SiliconFlow LLM 信号作为辅助因子
- 对比纯技术面策略 vs LLM 增强策略的效果

### 第三阶段：小资金实盘（6-12 个月）
- 美股：Alpaca 零成本实盘
- A 股：miniQMT（10 万门槛）
- 港股：富途 OpenAPI

### 第四阶段：全球扩展（12 个月+）
- 期货：vnpy + CTP
- 全球多市场：IBKR

## 目录结构
```
quant-trading/
├── AGENTS.md              # 开局引导
├── _sop/                  # 项目经验教训（SOP 体系）
├── tracking/              # 进度跟踪
├── scripts/               # 工具脚本（体验管理器等）
├── research/              # 策略研究
│   ├── data/              # 数据源模块
│   ├── strategies/        # 策略代码
│   └── notebooks/         # Jupyter 分析
└── README.md
```

## 技术栈
- 语言：Python 3.14+
- 环境管理：uv
- 数据源：AKShare / Tushare / yfinance / Polygon.io
- 回测：VectorBT / backtesting.py
- LLM：SiliconFlow（DeepSeek-V3.2 / Qwen2.5）
- 多智能体：TradingAgents-CN
- 知识管理：Obsidian + Cognee 语义搜索
- 实盘接口：Alpaca / miniQMT / IBKR
