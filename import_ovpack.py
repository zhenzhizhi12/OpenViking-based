import argparse
from pathlib import Path

import openviking as ov

from repo_runtime import ensure_runtime_configs


def main():
    runtime = ensure_runtime_configs()

    parser = argparse.ArgumentParser(description="Import ovpack into OpenViking")
    parser.add_argument("--file", default="release_data/application-dev.ovpack", help="ovpack file path")
    parser.add_argument("--target", default="viking://resources", help="Import target URI")
    parser.add_argument("--force", action="store_true", help="Overwrite existing target if needed")
    parser.add_argument(
        "--vectorize",
        action="store_true",
        help="Re-vectorize after import (default: false, to avoid extra cloud cost)",
    )
    parser.add_argument("--url", default=runtime["openviking_url"], help="OpenViking server URL")
    args = parser.parse_args()

    ovpack_path = Path(args.file).resolve()
    if not ovpack_path.exists():
        raise SystemExit(f"ovpack not found: {ovpack_path}")

    client = ov.SyncHTTPClient(url=args.url, timeout=float(runtime["timeout"]))
    client.initialize()

    result = client.import_ovpack(
        file_path=str(ovpack_path),
        target=args.target,
        force=args.force,
        vectorize=bool(args.vectorize),
    )
    client.close()

    print("Import finished")
    print(f"OVPACK: {ovpack_path}")
    print(f"TARGET: {args.target}")
    print(f"FORCE: {args.force}")
    print(f"VECTORIZe: {args.vectorize}")
    print(f"RESULT: {result}")


if __name__ == "__main__":
    main()
