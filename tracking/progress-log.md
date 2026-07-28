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
