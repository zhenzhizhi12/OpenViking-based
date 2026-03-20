"""
import_vectors.py - 将 export_vectors.py 导出的 JSON 文件导入到目标 OpenViking LevelDB。

用法：
    python import_vectors.py [--src JSON_FILE] [--workspace WORKSPACE] [--dry-run]

参数：
    --src         导入来源 JSON 文件（默认：与本脚本同目录下的 application-dev-vectors.json）
    --workspace   目标 OpenViking workspace 目录（含 vectordb/ 子目录）
                  默认自动检测（按顺序查找常见路径，或通过 --workspace 显式指定）
    --dry-run     只解析 JSON、不写入数据库，用于验证文件格式

注意事项：
    1. 运行前必须先停止 OpenViking 服务（OpenCode 插件 / openviking serve），
       否则 LevelDB 锁冲突会导致写入失败！
    2. 本脚本需在目标机器的 OpenViking venv 环境下执行：
       Windows: .venv\\Scripts\\python.exe import_vectors.py
       Linux/macOS: .venv/bin/python import_vectors.py
    3. 导入完成后重启服务，向量索引将自动从 LevelDB 重建。

同事本地典型 workspace 路径（OpenCode 插件模式）：
    D:\\Projects\\OpenCode\\openviking-test\\.openviking
    或 %USERPROFILE%\\.openviking
"""
import argparse
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# 常见默认 workspace 路径（按优先级排列），供自动检测用
CANDIDATE_WORKSPACES = [
    r"D:\Projects\OpenCode\openviking-test\.openviking",
    Path.home() / ".openviking",
    r"C:\Users\czc\AppData\Roaming\openviking",
]


def detect_workspace() -> str:
    """尝试自动找到目标 workspace"""
    for candidate in CANDIDATE_WORKSPACES:
        p = Path(candidate)
        if (p / "vectordb").exists():
            return str(p)
    return ""


def parse_args():
    parser = argparse.ArgumentParser(description="导入向量记录到 OpenViking LevelDB")
    parser.add_argument(
        "--src",
        default=str(ROOT / "application-dev-vectors.json"),
        help="来源 JSON 文件路径（由 export_vectors.py 生成）",
    )
    parser.add_argument(
        "--workspace",
        default="",
        help="目标 OpenViking workspace 目录（含 vectordb/ 子目录），留空则自动检测",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="只验证文件格式，不写入数据库",
    )
    parser.add_argument(
        "--from-uri-prefix",
        default="",
        help="来源 URI 前缀（用于重写 URI，例如 viking://resources/application-dev）",
    )
    parser.add_argument(
        "--to-uri-prefix",
        default="",
        help="目标 URI 前缀（用于重写 URI，例如 viking://resources/from-czc/application-dev）",
    )
    return parser.parse_args()


def remap_uri(uri: str, from_prefix: str, to_prefix: str) -> str:
    if not from_prefix or not to_prefix:
        return uri
    if uri == from_prefix:
        return to_prefix
    needle = from_prefix.rstrip("/") + "/"
    target = to_prefix.rstrip("/") + "/"
    if uri.startswith(needle):
        return target + uri[len(needle) :]
    return uri


async def do_import(
    src_path: Path,
    workspace: str,
    dry_run: bool,
    from_uri_prefix: str,
    to_uri_prefix: str,
):
    print(f"[import] 读取 {src_path} ...")
    with open(src_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    records = data.get("records", [])
    source_uri = data.get("source_uri", "unknown")
    total = data.get("total", len(records))
    vec_count = data.get("vector_count", 0)

    print(f"[import] 来源 URI : {source_uri}")
    print(f"[import] 记录总数 : {total}")
    print(f"[import] 含向量数 : {vec_count}")

    if to_uri_prefix and not from_uri_prefix:
        from_uri_prefix = source_uri

    if from_uri_prefix and to_uri_prefix:
        print(f"[import] URI 重写 : {from_uri_prefix}  ->  {to_uri_prefix}")
    elif from_uri_prefix or to_uri_prefix:
        print("[import] 警告：URI 重写参数不完整，已忽略（需同时提供 --from-uri-prefix 与 --to-uri-prefix）")
        from_uri_prefix = ""
        to_uri_prefix = ""

    if dry_run:
        print("[import] --dry-run 模式：验证通过，未写入数据库。")
        return

    from openviking.storage.viking_vector_index_backend import VikingVectorIndexBackend
    from openviking_cli.utils.config.vectordb_config import VectorDBBackendConfig

    cfg = VectorDBBackendConfig(
        backend="local",
        path=workspace,
        dimension=1024,
    )
    backend = VikingVectorIndexBackend(cfg)

    print(f"[import] 目标 workspace : {workspace}")
    print(f"[import] 开始写入 LevelDB ...")

    success = 0
    failed = 0
    remapped = 0
    batch_report = 200

    for i, rec in enumerate(records):
        try:
            payload = dict(rec)
            if from_uri_prefix and to_uri_prefix:
                old_uri = payload.get("uri", "")
                old_parent = payload.get("parent_uri", "")
                new_uri = remap_uri(old_uri, from_uri_prefix, to_uri_prefix)
                new_parent = remap_uri(old_parent, from_uri_prefix, to_uri_prefix)
                payload["uri"] = new_uri
                payload["parent_uri"] = new_parent
                if new_uri != old_uri or new_parent != old_parent:
                    remapped += 1

            await backend.upsert(payload)
            success += 1
        except Exception as e:
            failed += 1
            if failed <= 5:
                print(f"[import] !! 写入失败 [{i}] {rec.get('uri', '?')}: {e}")

        if (i + 1) % batch_report == 0:
            print(f"[import] 进度：{i + 1}/{total}，成功 {success}，失败 {failed}")

    print(f"\n[import] 导入完成！成功 {success} 条，失败 {failed} 条")
    if from_uri_prefix and to_uri_prefix:
        print(f"[import] URI 已重写记录：{remapped} 条")
    if failed > 0:
        print("[import] 注意：有记录写入失败，请检查上方错误信息。")
    else:
        print("[import] 全部成功！请重启 OpenViking 服务以重建向量索引。")


def main():
    args = parse_args()
    src_path = Path(args.src)

    if not src_path.exists():
        print(f"[import] 错误：找不到来源文件 {src_path}")
        sys.exit(1)

    workspace = args.workspace
    if not workspace:
        workspace = detect_workspace()

    if not workspace and not args.dry_run:
        print("[import] 错误：无法自动检测 workspace 路径，请用 --workspace 显式指定")
        print("         示例：python import_vectors.py --workspace D:\\Projects\\OpenCode\\openviking-test\\.openviking")
        sys.exit(1)

    if not args.dry_run and not Path(workspace, "vectordb").exists():
        print(f"[import] 警告：{workspace}/vectordb 目录不存在，可能路径有误")
        ans = input("是否继续？(y/N): ").strip().lower()
        if ans != "y":
            sys.exit(1)

    asyncio.run(
        do_import(
            src_path,
            workspace,
            args.dry_run,
            args.from_uri_prefix,
            args.to_uri_prefix,
        )
    )


if __name__ == "__main__":
    main()
