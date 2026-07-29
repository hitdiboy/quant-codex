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

## 执行纪律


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

## SOP设计

### 规则与模型天生模式的冲突（2026-07-28）
**背景：** 经过多轮深度复盘，发现旧SOP（5信条7流程+输出纪律）的核心问题在于：模型训练决定了技术推理用英文+输出推理过程是固有行为，而旧SOP试图用规则禁止这个行为。规则越多违反越严重，形成负循环。

**根因：** 这不是单一规则的失败，而是设计方向错了——试图对抗模型天生模式，而不是接受并疏导它。

**规则：** SOP设计必须接受模型天生模式（英文技术推理+输出推理过程是训练决定的），通过角色标签（操作轮/汇报轮/求助轮）疏导输出格式，而不是通过禁止列表/判定尺子/严格约束来对抗。

**效果评估：** 3信条+5流程+角色标签的新SOP已写入，待观察运行效果。

---

## 版本记录
- 2026-07-28：新增"SOP设计 - 规则与模型天生模式的冲突"条目，解释旧SOP对抗模型天生模式导致负循环的根因分析。