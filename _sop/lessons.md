# 量化交易系统经验教训

## 2026-07-21 — 项目初始化

### 项目创建
- 从 Skill插件安装 项目复制 SOP 骨架，适配量化交易场景
- 跨项目共享 Cognee 索引，开局可搜索两项目经验
- 全局 P16 强制归档后重建索引，本项目中自动遵守

## 2026-07-21 — Obsidian 笔记归属约定

- 用户已在 Obsidian 库中手动建立 `quant-trading/` 文件夹
- 本项目所有 Obsidian 笔记（策略研究、回测记录、复盘、数据源踩坑、LLM 信号分析等）统一归到该文件夹，不散落到其他位置
- Codex 在创建或建议 Obsidian 笔记路径时，默认前缀 `quant-trading/`

## 2026-07-21 — experience_manager 支持 Obsidian 索引

- `scripts/experience_manager.py` 加入约定式 Obsidian 索引：默认自动扫描 `Documents\Obsidian Vault\<项目名>\` 下的 `.md`
- 新增 `--no-obsidian` 跳过；`--extra-path <目录>` 可多次追加任意目录
- 首次实测 6/6 成功（5 份 SOP + 1 份 `0-项目主页.md`）
- 根因逻辑：Obsidian 是"决策与选型理由"层，Cognee 应能同时搜到"执行经验（_sop/）"和"决策思考（Obsidian）"
