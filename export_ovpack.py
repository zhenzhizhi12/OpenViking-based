import argparse
import hashlib
from pathlib import Path

import openviking as ov

from repo_runtime import ensure_runtime_configs


def sha256_of_file(file_path: Path) -> str:
    h = hashlib.sha256()
    with file_path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    runtime = ensure_runtime_configs()

    parser = argparse.ArgumentParser(description="Export OpenViking resource to ovpack")
    parser.add_argument("--uri", default="viking://resources/application-dev", help="Resource URI to export")
    parser.add_argument("--out", default="release_data/application-dev.ovpack", help="Output ovpack file path")
    parser.add_argument("--url", default=runtime["openviking_url"], help="OpenViking server URL")
    args = parser.parse_args()

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    client = ov.SyncHTTPClient(url=args.url, timeout=float(runtime["timeout"]))
    client.initialize()

    exported = client.export_ovpack(uri=args.uri, to=str(out_path))
    client.close()

    exported_path = Path(exported).resolve() if exported else out_path
    digest = sha256_of_file(exported_path)

    print("Export finished")
    print(f"URI: {args.uri}")
    print(f"OVPACK: {exported_path}")
    print(f"SHA256: {digest}")


if __name__ == "__main__":
    main()
