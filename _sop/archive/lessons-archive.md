# 已归档经验教训（历史档案）

> 本文件存放从 lessons.md 中移出的过时/已升格/一次性经验。用 rg "关键词" _sop/archive/ 查询。
> 归档判定标准：①已升格为 SOP.md 核心规则 ②涉及的技术已废弃 ③单次排障过程（结论已提取）④环境已变更。

---

## experience_manager 支持 Obsidian 索引（Cognee 技术已废弃）

**背景：** scripts/experience_manager.py 加入约定式 Obsidian 索引，默认自动扫描 Documents\Obsidian Vault\<项目名>\ 下的 .md。
**规则（已不适用）：** 新增 --no-obsidian 跳过；--extra-path <目录> 可多次追加任意目录。
**归档原因：** Cognee 已废弃，experience_manager.py 已归档。Obsidian 笔记路径约定已保留在 SOP.md 附录 D7。

---

## 版本记录
- 2026-07-27：首次创建。从 lessons.md 迁移 Cognee 相关条目。
