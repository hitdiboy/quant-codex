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
