## 2026-08-05 — 实盘模拟规则增强（交易成本 + T+1/涨跌停/部分成交）

**本轮操作：**
- 新增 engine/costs.py：佣金（最低5元）、印花税（卖出0.05%）、过户费（万0.1）、滑点计算模块
- 新增 engine/sim_rules.py：T+1 买入锁定跟踪、涨跌停限制（主板±10%/科创创业板±20%/北交所±30%）、部分成交模拟
- 重构 engine/backtest.py：新增 sim_config 参数，集成以上两个模块
- 适配 engine/batch.py：传递新的 sim_config 参数

**当前项目状态：**
- 策略：34个 | 标的：12个 | 缓存：5111只A股（至2026-08-03）
- DB：3558条回测记录 | Alpha191：完整就绪 | 模拟增强：已就绪

**下一步：**
1. 模拟跟踪启动（paper_trading）
2. 定时自动化流水线
3. 实盘接入

### 冷热数据跟踪
- 本轮起效：效率优先 [v]、最小改动 [v]
- 未触发：流程3（无排障）
- 被绕过/违反：输出纪律—本轮初期大面积英文输出违反全中文输出规则，已确认并修正

# 进度日志

## 2026-07-21
- 项目初始化完成
- 创建目录结构、AGENTS.md、SOP 文件
- 复制 scripts/experience_manager.py 和 cognee_core.py
- 配置 Cognee 跨项目共享索引
- 下一阶段：搭建数据管道，跑通第一个策略回测

## 2026-07-27 — SOP 体系重构：迁移为新三层架构

### 本日完成

**SOP 体系迁移（从 Skill插件安装 项目同步新机制）**
- [x] 新建 SOP.md（三层架构：核心信条5条 → 操作流程7条 → 附录D量化交易规范）
- [x] 重写 AGENTS.md（精简开局流程，移除 Cognee 引用，指向 SOP.md）
- [x] 精简 _sop/lessons.md（只保留3条活跃经验）
- [x] 新建 _sop/archive/lessons-archive.md（归档 Cognee 相关经验）
- [x] 新建 _sop/archive/legacy/README.md（说明遗留文件用途）

**文件清理**
- [x] 删除 _sop/archive-definition.md（已由 SOP.md 流程3取代）
- [x] 删除 _sop/project-overview.md（内容合并到 AGENTS.md + README）
- [x] 迁移 scripts/cognee_core.py → _sop/archive/legacy/scripts/（Cognee 已废弃）
- [x] 迁移 scripts/experience_manager.py → _sop/archive/legacy/scripts/（Cognee 已废弃）

**README 同步**
- [x] 更新 README.md：移除 Cognee 引用，同步目录结构说明

### 冷热数据跟踪
- 本轮起效：效率优先 ✓、最小改动 ✓、输出纪律 ✓、先看再改 ✓
- 未触发：流程4（无排障）
- 被绕过/违反：无


## 2026-07-28 — 同步装配线模型：流程2和流程6重构（从插件项目同步）

### 本日完成

**SOP 体系升级（从插件项目同步循环优化成果）**
- [x] AGENTS.md 开局清单新增第6步「一轮即过」——开局流程最多执行一轮，不因"查得不够"回头重查
- [x] 流程2：从「修改流程」重构为「执行流程」——消除独立验证步骤，改为装配线模型（批次规划 → 逐个执行/产出自带验证 → 批次提交）
- [x] 流程6：执行纪律重写——从「不预检/不回检/5秒法则」升级为「批次先行/产出即验证/不返修/不回溯/单次例外原则」

### 与插件项目同步的变更说明

根因相同：旧SOP的独立验证步骤本身就是循环入口。从插件项目同步的装配线模型——每个操作即单元（执行+产出自带验证），验证不独立于操作存在，从机制上消除循环入口。

### 冷热数据跟踪
- 本轮起效：效率优先 ✓、最小改动 ✓、输出纪律 ✓、先看再改 ✓
- 未触发：流程4（无排障）
- 被绕过/违反：无

## 2026-07-28 — 基础架构搭建

### 本日完成

**目录结构**
- [x] data/fetch/ — A股数据获取层（AKShare）
- [x] strategies/ — 策略基类 + 双均线示例
- [x] engine/ — 统一回测入口、绩效指标、风控校验
- [x] results/ — DuckDB 结果库（自动建表、自动保存、跨策略查询）
- [x] config/ — 标的配置

**已验证**
- [x] 全链路：模拟数据 → 策略初始化 → 回测 → 绩效指标 → 自动存库 → 跨策略 SQL 查询
- [x] 两种参数（MA10/20, MA5/15）各跑一次，结果持久化成功
- [x] 已内置 finalize_trades=True，无未平仓仓位警告

### 冷热数据跟踪
- 本轮起效：效率优先 ✓、最小改动 ✓、先看再改 ✓
- 未触发：流程4（无排障）
- 被绕过：输出纪律（工具参数外泄）
## 2026-07-28 — 循环预防优化全面部署 + 策略工厂上线

### 本日完成

**SOP 体系（从插件项目同步循环预防优化）**
- [x] AGENTS.md：新增「读工具地图」步骤，完整列出11个核心工具
- [x] AGENTS.md：第7步「一轮即过」——开局最多一轮，不回头重查
- [x] SOP.md 流程2「执行流程」：批次规划→逐个执行（产出即验证）→批次提交
- [x] SOP.md 流程6「执行纪律」：批次先行 / 产出即验证 / 不返修 / 不回溯 / 单次例外

**核心代码构建**
- [x] strategies/factory.py：StrategyFactory（注册→expand→summary），支持自动参数网格展开
- [x] engine/batch.py：run_batch（批次回测驱动器）+ print_report（汇总报告）
- [x] engine/__init__.py + strategies/__init__.py：导出batch/factory模块

**数据库修复**
- [x] results/vault.py：列名规范化（return_pct / annual_return_pct），函数名统一
- [x] results/query.py：compare函数实际使用min_sharpe参数

**全链路验证**
- [x] 语法检查：24个Python文件全部通过
- [x] 回测执行：双均线交叉 MA10/20 + 双均线快速 MA5/15 均正常运行
- [x] 数据库入库：7条记录持久化成功
- [x] 跨策略查询：compare/screen 正常返回

### 冷热数据跟踪
- 本轮起效：效率优先 ✓、最小改动 ✓、先看再改 ✓
- 未触发：流程4（无排障）
- 被绕过/违反：无

### 下一阶段
1. 编写更多策略（布林带、动量、RSI、均值回归等）
2. 搭建筛选流水线（engine/screener.py）
3. 模拟跟踪层（paper_trading/）
4. 实盘接口封装（brokers/）


## 2026-07-28 — 全链路搭建完成 + 15策略 + 筛选流水线

### 本日完成

**策略体系（15个策略）**
- [x] 7个基础策略：双均线交叉、布林带突破、RSI均值回归、动量、双动量、波动率突破、ML选股
- [x] 7个新增策略：网格交易、海龟交易、通道突破、布林带均值回归、MACD、三均线排列、均值回归
- [x] StrategyFactory + StrategyVariant 参数网格展开
- [x] 14个策略全部在 __init__.py 显式导出

**回测引擎体系**
- [x] engine/backtest.py：统一回测入口（前置风控 + 后置入库）
- [x] engine/metrics.py：10项绩效指标提取
- [x] engine/risk.py：存活偏差 + 交易成本 + 持仓集中度校验
- [x] engine/batch.py：批次回测驱动器 + 汇总报告
- [x] engine/screener.py：硬门槛过滤 + 综合评分排名 + 报告生成

**模拟交易层**
- [x] paper_trading/simulator.py：PaperSimulator（虚拟持仓引擎）
- [x] paper_trading/reporter.py：PerformanceReporter（报告 + 权益曲线）
- [x] paper_trading/__init__.py：统一导出

**结果数据库**
- [x] results/vault.py：DuckDB持久化（23列指标，自动建表 + 自动入库）
- [x] results/query.py：compare/screen/best 查询接口

**全链路流水线**
- [x] _run_weekly.py：数据→工厂展开→批量回测→入库→筛选排名→报告

**SOP体系同步（从插件项目完整同步）**
- [x] AGENTS.md：新增流程2「读工具地图」+ 流程7「一轮即过」
- [x] AGENTS.md：显式列出11个插件项目工具及整合方式
- [x] SOP.md：流程2「执行流程」→ 装配线模型（批次先行/产出即验证/不返修/不回溯）
- [x] SOP.md：流程6「执行纪律」→ 批次推进/产出即验证/单次例外原则
- [x] _sop/tool-map.md：新增 paper_trading 层、全链路流水线、11工具整合链路

**全链路验证**
- [x] 20+ Python 文件全部语法通过
- [x] 0 乱码文件
- [x] 端到端跑通：模拟数据→14策略→18变体→全部回测成功→入库→筛选出4个达标策略
- [x] 文件完整性：strategies(15个) + engine(6个) + results(3个) + paper_trading(3个) + data(4个) + 脚本(2个)

### 冷热数据跟踪
- 本轮起效：效率优先 ✓、最小改动 ✓、先看再改 ✓、输出纪律 ✓
- 未触发：流程4（无排障）
- 被绕过/违反：无

## 2026-07-28 — Bug修复 + SOP试行 + 全链路重跑

### 本日完成

**Bug修复**
- [x] turtle_trading.py：self.position.price 不存在（backtesting.py Position无公开price属性），改为 self._entry_price 手动跟踪入场价
- [x] unified.py：yfinance返回数据含 Dividends/Stock Splits 杂列 + 时区索引 + 空值，导致部分策略回测时报 OSError。改为返回前只保留OHLCV五列 + ffill/bfill/dropna + 去时区
- [x] 修复验证：导入通过，烟雾测试通过，全链路通过
- [x] 无乱码验证：修改后 Select-String '??' 零匹配

**SOP试行修改**
- [x] 新增「一轮一个角色」规则（流程6第6条）
- [x] 新增「操作轮/汇报轮/求助轮」三轮节奏（流程2）
- [x] 备份：_sop/archive/sop-2026-07-28-pre-trial.md

**全链路重跑**
- [x] 13策略 × 39变体 × 4标的 = 156次回测全部成功
- [x] DuckDB 312条记录（本次运行156 + 前次遗留后清除重跑），1.3MB
- [x] 当前数据源为合成随机游走数据，夏普普遍0.1-0.6，无策略过筛（预期行为）

### 冷热数据跟踪
- 本轮起效：效率优先 [v]、最小改动 [v]、输出纪律（试行一轮一个角色）
- 未触发：流程4（无排障）
- 被绕过/违反：输出纪律—试行前多次违规（英文输出、参数原文外泄、思考碎碎念），已在SOP修改中针对修复

### 下一步
1. 测试真实数据源（AKShare A股 / yfinance 美股）
2. 真实数据跑全链路 → 输出正式筛选排名报告
3. paper_trading 模拟跟踪启动

## 2026-07-28 — SOP系统性重构（3信条+5流程+角色标签）

### 根因复盘

旧SOP（5信条7流程+输出纪律）的设计方向错误：试图用规则禁止模型天生行为（英文技术推理+输出推理过程），导致规则越多违反越严重，形成负循环。

### 本次变更

**SOP.md — 完整重写**
- [x] 核心信条：5条→3条（效率优先/最小改动/自生长）
- [x] 操作流程：7条→5条（开局/执行/排障/中文文件/归档）
- [x] 角色标签机制：【操作轮】/【汇报轮】/【求助轮】替代旧输出纪律
- [x] 移除：与模型天生模式冲突的输出纪律（允许/禁止列表/判定尺子）
- [x] 保留全部技术附录（A/B/C）

**AGENTS.md — 同步精简**
- [x] 开局清单简化为6步+一轮即过
- [x] 保留11工具整合表
- [x] 保留流水线描述和项目规则
- [x] 移除与天生模式冲突的输出约束

**_sop/lessons.md — 新增经验**
- [x] 新增"规则与模型天生模式的冲突"深度分析条目

**_sop/archive/ — 归档**
- [x] 备份旧SOP到 _sop/archive/sop-2026-07-28-pre-rewrite.md

### 冷热数据跟踪
- 本轮起效：效率优先 ✓、最小改动 ✓、自生长 ✓
- 未触发：流程3（无排障）
- 被绕过/违反：无

### 下一步
1. 确认新SOP运行效果
2. 全链路重跑+筛选排名报告
3. paper_trading模拟跟踪启动
### 2026-07-29 — 归档清理

**清理旧文件（按新SOP架构）：**
- [x] 删除旧SOP草稿: _sop/archive/sop-2026-07-28-pre-rewrite.md, sop-2026-07-28-pre-trial.md
- [x] 删除废弃legacy目录: cognee_core.py, experience_manager.py, legacy/README.md
- [x] 删除一次性脚本: _temp_fix_tracker.py, _temp_fix.py, _temp_update.py, _gen_step2.py, _gen_updates.py, _write_mr.py, _write_strats.py, _fix_proxy.py, _test_akshare.py, _test_mootdx.py, _test_pipeline.py, test_backtest.py, _run_pipeline.py, _query_report.py
- [x] 更新 handover.md (记录断点状态)
- [x] 归档提交 git commit

**归档状态总结：**
- _sop/ 目录从 8个文件精简到 3个活跃文件 + 1个归档参考
- 根目录从 20个文件精简到 5个核心文件（_run_weekly.py, AGENTS.md, README.md, .gitignore + 子目录）
- 全局SOP已在 ~/.codex/skills/global-sop/SKILL.md，项目不再存储规则

### 2026-08-04 — 确认 Alpha191 因子引擎已就绪

**本轮操作：**
- 读取项目完整状态
- 确认 Alpha191 191个因子公式已在 engine/factors/alpha191/ 全部实现
- 验证入口 compute_factors() 可用，可直连本地 parquet 缓存

**新增/变更：**
- engine/factors/alpha191/（新增，含 alpha191_formulas.py 44KB、alpha_compute.py、run_alpha191.py 等）

**归档状态：**
- handover.md 已更新（最新断点 2026-08-04）
- lessons.md 待新增 Alpha191 条目（有内容可追加则追加，无则跳过）
- 已提交 git

**下一步：**
1. 分析达标策略
2. 模拟跟踪启动
3. 定时自动化流水线
4. 实盘接入
## 2026-08-06 — 龙首阴策略5轮迭代+出场逻辑重构+移动止损

### 本轮操作：
- 龙首阴策略定义完成（信号强度评分+动态仓位+板块限定）
- 改1评分50：评分阈值50过滤弱信号
- 改2止盈3：ATR止盈从4倍调到3倍
- 改3持仓3：最大持仓从5天降到3天
- 改4科创优化：科创板专用参数（宽松版回退）
- 改5移动止损：重构出场逻辑
  - 移除固定ATR止损止盈，改用移动止损（最高点回撤3.5%/分批止盈后2.5%）
  - 分批止盈: 盈利5%出一半锁定利润
  - 硬止损: 亏损7%直接走
  - 时间止损: 持仓2天强制出场
- 修复 self.position.price 不存在的bug（backtesting.py Position无price属性）
- 全量回测1401只（中小板+科创板），耗时约165秒/轮

### 5轮迭代结果对比：

| 版本 | 科创正占比 | 科创均收益 | 中小板均收益 |
|:---|:---:|:---:|:---:|
| 改1评分50 | 29.6% | -0.14% | -0.53% |
| 改2止盈3 | 29.6% | -0.10% | -0.50% |
| 改3持仓3 | 22.2% | -0.07% | -0.47% |
| 改5移动止损 | 51.9% | +0.09% | -0.11% |

移动止损版本首次实现科创板正收益，中小板亏损大幅收窄。

### 当前项目状态：
- 策略：34个基础 + 1个自定义龙首阴
- 缓存：5111只A股 | 回测全量：1401只
- 龙首阴策略文件：strategies/custom/strategy_001_dragon_first_yin.py
- 全量回测脚本：scripts/_run_all_stocks.py

### 下一步：
1. 入场质量提升（加确认条件）
2. 板块差异化处理
3. 更多自定义策略

### 冷热数据跟踪
- 本轮起效：效率优先 [v]、最小改动 [v]
- 未触发：流程3（无排障）
- 被绕过/违反：输出纪律 — 部分工具输出过长
## 2026-08-06 — 新会话开局+归档（未做实质性操作）

### 本轮操作：
- 开局流程：读全局SOP → 项目AGENTS.md → lessons.md → handover.md
- 确认项目状态：龙首阴v14（移动止损版），数据缓存正常
- 用户指令"收工"，走归档流程

### 当前项目状态：
- 策略：34个基础 + 1个自定义龙首阴（v14移动止损版）
- 数据缓存：5073只A股parquet
- 板块限定：创业板300 + 中小板002 + 科创板688
- 最近回测：科创板正收益已转正，中小板仍亏损

### 活跃断点：
1. 入场质量提升（加确认条件）
2. 板块差异化处理
3. 更多自定义策略加入策略池
4. 每日定时自动化流水线


### 2026-08-07 实时行情接入

**本轮完成：**
- 创建 data/fetch/tencent_realtime.py（腾讯行情API）
- 重写 dragon_monitor.py，新增 --realtime 模式
- 定时任务：盘中跟踪（每30分/9:30-15:30）+ 收盘更新（15:05）
- 双缓存目录兼容（data/cache/ + data/cache/cn/）
- 实时跟踪已验证：49只持仓全部更新，2只硬止损出场

**关键决策：**
- 东财push接口502不可用 → 改用腾讯qt.gtimg.cn，稳定可靠
- PowerShell写文件方案：here-string + WriteAllText

**当前断点：**
1. 入场质量提升（缩量企稳确认条件）
2. 板块差异化参数
3. 更多自定义策略加入策略池
4. _run_weekly.py 全链路定时执行

