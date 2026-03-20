"""
export_vectors.py - 从本地 LevelDB 导出指定 URI 树下的全部向量记录到 JSON 文件。

用法：
    python export_vectors.py [--uri URI_PREFIX] [--out OUTPUT_FILE] [--workspace WORKSPACE]

默认值：
    --uri       viking://resources/application-dev
    --out       release_data/application-dev-vectors.json
    --workspace ov_workspace（相对于本脚本所在目录）

注意：运行前请确保 OpenViking 服务已停止，避免 LevelDB 文件锁冲突！
"""
import argparse
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def parse_args():
    parser = argparse.ArgumentParser(description="导出 OpenViking 向量记录到 JSON")
    parser.add_argument(
        "--uri",
        default="viking://resources/application-dev",
        help="要导出的 URI 根路径（含其所有子节点）",
    )
    parser.add_argument(
        "--out",
        default=str(ROOT / "release_data" / "application-dev-vectors.json"),
        help="输出 JSON 文件路径",
    )
    parser.add_argument(
        "--workspace",
        default=str(ROOT / "ov_workspace"),
        help="OpenViking workspace 目录（含 vectordb/ 子目录）",
    )
    return parser.parse_args()


async def export(uri_root: str, out_path: Path, workspace: str):
    from openviking.storage.expr import Or, PathScope
    from openviking.storage.viking_vector_index_backend import VikingVectorIndexBackend
    from openviking_cli.utils.config.vectordb_config import VectorDBBackendConfig

    cfg = VectorDBBackendConfig(
        backend="local",
        path=workspace,
        dimension=1024,
    )

    backend = VikingVectorIndexBackend(cfg)

    # 所有字段
    ALL_FIELDS = [
        "id", "uri", "type", "context_type",
        "vector", "sparse_vector",
        "created_at", "updated_at",
        "active_count", "parent_uri", "level",
        "name", "description", "tags", "abstract",
        "account_id", "owner_space",
    ]

    # 用 Or 组合：精确匹配根节点 + 所有子孙节点
    filter_expr = Or([
        PathScope("uri", uri_root, depth=0),   # 根节点本身
        PathScope("uri", uri_root, depth=-1),  # 全部子孙（无限深度）
    ])

    records = []
    batch_size = 500
    offset = 0

    print(f"[export] 开始从 {workspace} 导出 {uri_root} 的向量记录 ...")

    while True:
        batch = await backend.query(
            filter=filter_expr,
            limit=batch_size,
            offset=offset,
            output_fields=ALL_FIELDS,
        )
        if not batch:
            break
        records.extend(batch)
        print(f"[export] 已读取 {len(records)} 条记录 ...")
        if len(batch) < batch_size:
            break
        offset += batch_size

    print(f"[export] 共导出 {len(records)} 条记录")

    # 统计 vector 非空条数
    vec_count = sum(1 for r in records if r.get("vector"))
    print(f"[export] 其中含向量的记录：{vec_count} 条")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "source_uri": uri_root,
                "total": len(records),
                "vector_count": vec_count,
                "records": records,
            },
            f,
            ensure_ascii=False,
            indent=None,  # 不格式化，节省空间
        )

    size_mb = out_path.stat().st_size / 1024 / 1024
    print(f"[export] 已写入 {out_path}（{size_mb:.1f} MB）")


def main():
    args = parse_args()
    out_path = Path(args.out)
    asyncio.run(export(args.uri, out_path, args.workspace))


if __name__ == "__main__":
    main()
