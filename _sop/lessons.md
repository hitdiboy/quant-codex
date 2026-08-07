# 项目教训（活跃经验）

> 本文件只保留当前仍适用的经验教训。过时/已升格/废弃的条目已移入 _sop/archive/lessons-archive.md。
> 用 rg "关键词" _sop/lessons.md 搜索。

---

## 项目初始化

### 从 Skill插件安装 项目复制 SOP 骨架
**背景：** 项目创建时从 Skill插件安装 项目复制 SOP 骨架，适配量化交易场景。
**规则：** 跨项目共享 SOP 设计模式，但每个项目根据自身领域适配具体内容。

### Obsidian 笔记归属约定
**背景：** 用户已在 Obsidian 库中手动建立 `quant-trading/` 文件夹。
**规则：** 本项目所有 Obsidian 笔记（策略研究、回测记录、复盘、数据源踩坑、LLM 信号分析等）统一归到该文件夹，不散落到其他位置。Codex 在创建或建议 Obsidian 笔记路径时，默认前缀 `quant-trading/`。

---

## 版本记录
- 2026-07-27：精简重构。过时条目（Cognee相关）移入 _sop/archive/lessons-archive.md。

---

## 代码修复

### backtesting.py Position 无公开 price 属性
**背景：** 海龟交易策略中 `self.position.price` 访问仓位入场价，但 backtesting.py 的 Position 类存储 price 时用了 `__price`（双下划线，名称修饰），不对外公开。
**规则：** 使用 backtesting.py 时，如需仓位入场价，必须在 buy() 时手动保存 `self._entry_price = self.data.Close[-1]`，不可依赖 `self.position.price`。

### unified.py yfinance 数据必须清洗
**背景：** yfinance Ticker.history() 返回的 DataFrame 包含 Dividends、Stock Splits 等杂列，且索引带 America/New_York 时区，未被统一数据入口过滤时会导致部分策略回测时报 OSError: [Errno 22] Invalid argument。
**规则：** 统一数据入口返回前必须执行三步清洗：只保留 [Open,High,Low,Close,Volume] 五列 → ffill().bfill().dropna() → 索引去时区。

---

## 项目清理
**背景：** 新全局SOP（~/.codex/skills/global-sop/SKILL.md）成为唯一规则源后，项目内旧SOP草稿（_sop/archive/）、废弃技术（legacy/）、一次性脚本（_temp_* _gen_* _test_*等）已无保留价值。
**规则：** 全局SOP定稿后，项目内旧SOP草稿即时归档清理，不在archive中保留多版历史；一次性脚本使用完后即刻删除，不留在根目录。

---

## 因子引擎

### Alpha191 已在 engine/factors/alpha191/ 完整实现
**背景：** 用户询问 Alpha191 因子体系是否可用以及具体内容。检查发现本项目 engine/factors/alpha191/ 下已有完整实现：
- alpha191_formulas.py（44KB）：191 个因子公式，从 alpha001 到 alpha191 全部覆盖
- alpha_compute.py：多线程并行调度，自动用满 CPU
- alpha_formulas_utils.py：50+ 算子工具函数（delay/rank/corr/cov/ema 等）
- run_alpha191.py：入口，直连本地 parquet 缓存构建矩阵再计算

**规则：** 需因子计算时直接调用 compute_factors(codes=[...]) 即可，无需额外安装或从外部导入。Alpha191 是公式体系（不是软件包），已在本地实现为 Python 函数。

---

## 版本记录
- 2026-08-04：新增"因子引擎 - Alpha191 已在 engine/factors/alpha191/ 完整实现"条目。
## 策略迭代

### 龙首阴策略的出场逻辑：固定ATR止损不如移动止损
**背景：** 龙首阴策略（连续涨停后首阴博弈第二波拉升）经过4轮参数优化后仍持续亏损。核心问题是固定ATR止损止盈（sl/tp）无法适应A股的高波动特性——止损吃太深、止盈难触发，大部分单子耗到时间到期割肉。
**规则：** 对高波动短线策略，移动止损（从持仓最高点回撤一定比例出场）比分批止盈（盈利到目标出一半锁利）组合，效果显著优于固定ATR止损止盈。龙首阴案例中，移动止损将科创板正占比从22.2%提升到51.9%，平均收益从-0.07%扭正到+0.09%。

---

## 版本记录
- 2026-08-06：新增"策略迭代-龙首阴策略出场逻辑"条目。
---

## 数据源

### 腾讯行情API优先于东方财富API
**背景：** 为龙首阴策略接入实时行情时，东方财富 push2.eastmoney.com 始终返回502（Clash Verge代理下和不代理都失败），而腾讯 qt.gtimg.cn 稳定可靠。
**规则：** A股实时行情优先使用腾讯行情API（qt.gtimg.cn），格式简单、响应快、支持批量查询（最多50只/批），东财push接口仅作兜底。

### parquet缓存双目录兼容
**背景：** A股缓存数据可能存放在 data/cache/（直接存放）或 data/cache/cn/（子目录）两个位置，读取时必须兼容两种路径。
**规则：** 读取缓存时先查 data/cache/{code}.parquet，不存在时再查 data/cache/cn/{code}.parquet。

---

## 技术操作

### PowerShell写文件最佳实践
**背景：** 多次尝试用python -c + PowerShell quoting写入大文件失败（嵌套引号、反斜杠转义等问题），最终找到可靠方案。
**规则：** 写入大Python文件时，用PowerShell here-string（@''@）配合 [System.IO.File]::WriteAllText()，单次写入整份内容。分段追加用 Add-Content -Encoding UTF8 但需注意边界换行。

### 腾讯批量行情接口限50只/批
**背景：** 腾讯 qt.gtimg.cn 的批量查询接口通过逗号拼接多个股票代码，实测一次最多支持约50只，超过部分不会返回。
**规则：** 请求腾讯批量行情时，每批不超过50只，循环分批请求，间隔0.5秒。

---

## 版本记录
- 2026-08-07：新增"数据源-腾讯行情API优先"、"数据源-parquet缓存双目录"、"技术操作-PowerShell写文件"、"技术操作-腾讯批量行情限50只"四条经验。
