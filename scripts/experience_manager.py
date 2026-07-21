"""SOP-Cognee 经验管理器

将项目经验教训（_sop/lessons.md、tracking/progress-log.md 等）
索引到 Cognee，实现语义化搜索和跨项目知识复用。

用法：
    python scripts/experience_manager.py search "中国语文乱码"     -- 搜索经验
    python scripts/experience_manager.py index                 -- 索引本项目的 SOP 文件
    python scripts/experience_manager.py index --path <目录>   -- 索引指定项目的 SOP 文件
"""

import os
import sys
import asyncio
import argparse
from pathlib import Path

# 确保项目根目录在 Python 路径中
_HERE = Path(__file__).resolve().parent
_PROJECT_ROOT = _HERE.parent
sys.path.insert(0, str(_PROJECT_ROOT))


def init_backend():
    """初始化 Cognee（调用 cognee_core.setup_only + 手动 import + patch）"""
    import scripts.cognee_core as core
    ctx = core.setup_only()
    import cognee
    core._patch_tokenizer(cognee)
    return cognee, ctx


async def index_sop_file(filepath: str, dataset: str = "sop_experiences"):
    """将单个 SOP 文件的内容索引到 Cognee"""
    cognee, _ = init_backend()
    path = Path(filepath)
    if not path.exists():
        return False
    content = path.read_text(encoding="utf-8")
    tagged = f"[来源: {path.name}] [路径: {path.parent.name}/{path.name}]\n{content}"
    try:
        result = await cognee.add(tagged, dataset)
        print(f"  [OK] 已索引: {path.name} ({len(content)} 字符)")
        return True
    except Exception as e:
        print(f"  [FAIL] 索引失败 {path.name}: {e}")
        return False


async def search_experience(query: str, dataset: str = "sop_experiences", top_k: int = 5, auto_reindex: bool = True):
    """在 Cognee 中搜索相关经验，索引为空时自动重建"""
    cognee, config = init_backend()
    
    # 自动检查并重建索引（如果为空）
    if auto_reindex:
        try:
            test_result = await cognee.search("test")
            if not test_result:
                print("  [INFO] 检测到索引为空，正在自动重建...")
                await index_project(os.getcwd())
        except Exception:
            print("  [INFO] 索引可能损坏，正在自动重建...")
            await index_project(os.getcwd())
    try:
        results = await cognee.search(query)
        if not results:
            print("  [INFO] 未找到相关经验")
            return []
        print(f"  [OK] 找到 {len(results)} 条结果:\n")
        for i, r in enumerate(results, 1):
            text = str(r)
            if len(text) > 300:
                text = text[:300] + "..."
            print(f"  {i}. {text}\n")
        return results
    except Exception as e:
        print(f"  [FAIL] 搜索失败: {e}")
        return []


async def index_project(root_path: str):
    """索引项目中的所有 SOP 文件"""
    cognee, ctx = init_backend()
    root = Path(root_path).resolve()
    sop_dir = root / "_sop"
    tracking_dir = root / "tracking"

    indexed = 0
    failed = 0

    if sop_dir.exists():
        for f in sorted(sop_dir.glob("**/*.md")):
            ok = await index_sop_file(str(f), "sop_experiences")
            if ok: indexed += 1
            else: failed += 1

    if tracking_dir.exists():
        for f in sorted(tracking_dir.glob("**/*.md")):
            ok = await index_sop_file(str(f), "sop_experiences")
            if ok: indexed += 1
            else: failed += 1

    agents_md = root / "AGENTS.md"
    if agents_md.exists():
        ok = await index_sop_file(str(agents_md), "sop_experiences")
        if ok: indexed += 1
        else: failed += 1

    print(f"\n[RESULT] 索引完成: {indexed} 成功, {failed} 失败")

    # 知识图谱构建已跳过（SiliconFlow API 速率限制，搜索使用向量相似度）
    print("  [INFO] 知识图谱构建已跳过（搜索使用向量相似度）")

    return indexed, failed


# ===== 命令行入口 =====
def main():
    parser = argparse.ArgumentParser(description="SOP-Cognee 经验管理器")
    subparsers = parser.add_subparsers(dest="command", help="子命令")

    idx_p = subparsers.add_parser("index", help="索引 SOP 文件")
    idx_p.add_argument("--path", default=None, help="项目根目录（默认当前目录）")

    sch_p = subparsers.add_parser("search", help="搜索经验")
    sch_p.add_argument("query", help="搜索关键词")

    args = parser.parse_args()
    if args.command == "index":
        root = args.path or os.getcwd()
        asyncio.run(index_project(root))
    elif args.command == "search":
        asyncio.run(search_experience(args.query))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()