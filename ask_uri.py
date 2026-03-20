import argparse
import openviking as ov
from repo_runtime import ensure_runtime_configs


def main():
    runtime = ensure_runtime_configs()
    parser = argparse.ArgumentParser(description="Ask OpenViking and return top URIs")
    parser.add_argument("query", help="Natural language question")
    parser.add_argument("--topk", type=int, default=runtime["default_topk"], help="Number of top results")
    parser.add_argument("--url", default=runtime["openviking_url"], help="OpenViking server URL")
    parser.add_argument(
        "--target-uri",
        default="",
        help="Limit retrieval to this URI subtree, e.g. viking://resources/from-czc/application-dev",
    )
    args = parser.parse_args()

    client = ov.SyncHTTPClient(url=args.url, timeout=float(runtime["timeout"]))
    client.initialize()

    result = client.find(args.query, target_uri=args.target_uri, limit=args.topk)
    resources = getattr(result, "resources", [])

    print(f"Question: {args.query}")
    print(f"Server : {args.url}")
    print(f"Scope  : {args.target_uri or 'GLOBAL'}")
    print(f"Top {args.topk} URIs:")

    if not resources:
        print("No matched resources.")
        client.close()
        return

    for i, item in enumerate(resources[: args.topk], start=1):
        score = getattr(item, "score", None)
        uri = getattr(item, "uri", "")
        level = getattr(item, "level", "")
        abstract = (getattr(item, "abstract", "") or "").replace("\n", " ")
        if score is None:
            print(f"{i}. {uri}")
        else:
            print(f"{i}. [{score:.3f}] L{level} {uri}")
        if abstract:
            print(f"   {abstract[:140]}")

    client.close()


if __name__ == "__main__":
    main()
