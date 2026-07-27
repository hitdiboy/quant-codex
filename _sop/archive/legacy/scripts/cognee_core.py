import os
import sys
import asyncio
from pathlib import Path

"""
Cognee 核心初始化模块

本模块封装了在 Codex 沙箱中初始化 Cognee 所需的所有环境变量设置、
目录创建和 monkey-patch。提供两组函数：

- init_cognee(): 完整初始化并返回 cognee 模块（已打补丁）
- setup_only(): 仅设置环境变量和创建目录（适用于需要手动控制导入顺序的场景）

所有存储路径使用纯英文路径（%TEMP%），避免 Ladybug C++ 库的
中文路径问题。USERPROFILE 临时改为 %TEMP% 以解决 Ladybug
扩展安装的沙箱权限问题。
"""

# ============================================================
# 配置常量（可被环境变量覆盖）
# ============================================================

# SiliconFlow LLM（国内直连，无需代理）
DEFAULT_LLM_API_KEY  = "sk-xjcpozxcvxmjsqocqibmekvikgkwuvqkevgojhcgpbibdigm"
DEFAULT_LLM_ENDPOINT = "https://api.siliconflow.cn/v1"
DEFAULT_LLM_MODEL    = "openai/Qwen/Qwen2.5-7B-Instruct"

# SiliconFlow Embedding (BAAI/bge-m3, 1024 维)
DEFAULT_EMBEDDING_API_KEY     = "sk-xjcpozxcvxmjsqocqibmekvikgkwuvqkevgojhcgpbibdigm"
DEFAULT_EMBEDDING_ENDPOINT    = "https://api.siliconflow.cn/v1"
DEFAULT_EMBEDDING_MODEL       = "BAAI/bge-m3"
DEFAULT_EMBEDDING_DIMENSIONS  = "1024"
DEFAULT_EMBEDDING_PROVIDER    = "openai_compatible"


def setup_only(
    *,
    storage_base: str | None = None,
    llm_api_key: str | None = None,
    llm_endpoint: str | None = None,
    llm_model: str | None = None,
    embedding_api_key: str | None = None,
    embedding_endpoint: str | None = None,
    embedding_model: str | None = None,
    embedding_dimensions: str | None = None,
    embedding_provider: str | None = None,
) -> dict:
    """
    设置 Cognee 所需的环境变量和目录结构（不导入 cognee）。

    参数：
        storage_base: 存储根目录，默认 %TEMP%\\cognee_data
        各 API 参数可覆盖默认值

    返回：
        dict 包含：
            - 'storage_base': 实际使用的存储根目录
            - 'userprofile_original': 原始 USERPROFILE 值
            - 'lbdb_ext_dir': Ladybug 扩展目录
    """
    temp_dir = os.environ["TEMP"]

    # --- USERPROFILE hack：让 Ladybug 扩展安装到 TEMP 而非主目录 ---
    userprofile_original = os.environ.get("USERPROFILE", "")
    os.environ["USERPROFILE"] = temp_dir

    lbdb_ext_dir = os.path.join(
        temp_dir, ".lbdb", "extension", "0.17.0", "win_amd64"
    )
    os.makedirs(lbdb_ext_dir, exist_ok=True)

    # --- 存储路径 ---
    if storage_base is None:
        storage_base = os.path.join(temp_dir, "cognee_data")

    os.environ["DATA_ROOT_DIRECTORY"]   = os.path.join(storage_base, "data")
    os.environ["SYSTEM_ROOT_DIRECTORY"] = os.path.join(storage_base, "system")
    os.environ["CACHE_ROOT_DIRECTORY"]  = os.path.join(storage_base, "cache")
    os.environ["ENABLE_BACKEND_ACCESS_CONTROL"] = "false"
    os.environ["CACHING"] = "false"
    os.environ["COGNEE_SKIP_CONNECTION_TEST"] = "true"

    # --- LLM ---
    os.environ["LLM_API_KEY"]    = llm_api_key    or DEFAULT_LLM_API_KEY
    os.environ["LLM_ENDPOINT"]   = llm_endpoint   or DEFAULT_LLM_ENDPOINT
    os.environ["LLM_MODEL"]      = llm_model      or DEFAULT_LLM_MODEL

    # --- Embedding ---
    os.environ["EMBEDDING_API_KEY"]     = embedding_api_key     or DEFAULT_EMBEDDING_API_KEY
    os.environ["EMBEDDING_ENDPOINT"]    = embedding_endpoint    or DEFAULT_EMBEDDING_ENDPOINT
    os.environ["EMBEDDING_MODEL"]       = embedding_model       or DEFAULT_EMBEDDING_MODEL
    os.environ["EMBEDDING_DIMENSIONS"]  = embedding_dimensions  or DEFAULT_EMBEDDING_DIMENSIONS
    os.environ["EMBEDDING_PROVIDER"]    = embedding_provider    or DEFAULT_EMBEDDING_PROVIDER

    # --- 预创建目录 ---
    os.makedirs(os.path.join(storage_base, "system", "databases"), exist_ok=True)
    os.makedirs(os.path.join(storage_base, "data"), exist_ok=True)
    os.makedirs(os.path.join(storage_base, "cache"), exist_ok=True)

    return {
        "storage_base": storage_base,
        "userprofile_original": userprofile_original,
        "lbdb_ext_dir": lbdb_ext_dir,
    }


def _patch_tokenizer(cognee_module) -> None:
    """
    为 LiteLLMEmbeddingEngine 打补丁，解决 BAAI/bge-m3 不在
    tiktoken 模型列表中的 KeyError。
    """
    from cognee.infrastructure.databases.vector.embeddings import LiteLLMEmbeddingEngine
    _orig = LiteLLMEmbeddingEngine.LiteLLMEmbeddingEngine.get_tokenizer
    def _patched(self):
        try:
            return _orig(self)
        except KeyError:
            import tiktoken
            self.tokenizer = tiktoken.get_encoding("cl100k_base")
            return self.tokenizer
    LiteLLMEmbeddingEngine.LiteLLMEmbeddingEngine.get_tokenizer = _patched


def init_cognee(**kwargs) -> object:
    """
    完整初始化 Cognee 并返回已打补丁的 cognee 模块。

    等价于依次调用:
        1. setup_only(**kwargs)
        2. import cognee
        3. _patch_tokenizer(cognee)

    返回：cognee 模块对象
    """
    setup_only(**kwargs)
    import cognee
    _patch_tokenizer(cognee)
    return cognee


# ---- 命令行的快速测试 ----
# python scripts/cognee_core.py
if __name__ == "__main__":
    cognee = init_cognee()
    print(f"[OK] Cognee {cognee.__version__} 初始化完成")
    print(f"    存储目录: {os.environ.get('DATA_ROOT_DIRECTORY', 'N/A')}")
    print(f"    LLM: {os.environ.get('LLM_MODEL', 'N/A')}")
    print(f"    Embedding: {os.environ.get('EMBEDDING_MODEL', 'N/A')}")

    async def test():
        r = await cognee.add("快速测试文本", "test_init")
        print(f"    add() 成功: {r.status}")
        results = await cognee.search("测试")
        print(f"    search() 成功: {len(results)} 条结果")
        print(f"    示例: {results[0] if results else '(空)'}")

    asyncio.run(test())
    print("[DONE] 测试结束")
