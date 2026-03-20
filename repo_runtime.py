import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT_CONFIG_PATH = ROOT / "project_config.json"
RUNTIME_DIR = ROOT / ".runtime_openviking"


def _normalize_workspace(workspace_value: str) -> str:
    p = Path(workspace_value)
    if not p.is_absolute():
        p = (ROOT / p).resolve()
    return str(p).replace("\\", "/")


def load_project_config() -> dict:
    if not PROJECT_CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"Missing config file: {PROJECT_CONFIG_PATH}. Please create/fill project_config.json"
        )

    cfg = json.loads(PROJECT_CONFIG_PATH.read_text(encoding="utf-8"))

    api_key = cfg.get("api", {}).get("api_key", "").strip()
    if not api_key or api_key == "YOUR_SILICONFLOW_API_KEY":
        raise ValueError("Please set api.api_key in project_config.json")

    return cfg


def ensure_runtime_configs() -> dict:
    cfg = load_project_config()

    host = cfg["openviking"]["host"]
    port = int(cfg["openviking"]["port"])
    timeout = float(cfg["openviking"].get("timeout", 120.0))
    workspace = _normalize_workspace(cfg["openviking"]["workspace"])

    api_base = cfg["api"]["api_base"]
    api_key = cfg["api"]["api_key"]

    embedding_model = cfg["models"]["embedding_model"]
    embedding_dimension = int(cfg["models"]["embedding_dimension"])
    vlm_model = cfg["models"]["vlm_model"]

    embedding_max_concurrent = int(cfg["performance"].get("embedding_max_concurrent", 10))
    vlm_max_concurrent = int(cfg["performance"].get("vlm_max_concurrent", 20))

    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    ov_conf = RUNTIME_DIR / "ov.conf"
    ovcli_conf = RUNTIME_DIR / "ovcli.conf"

    server_conf = {
        "storage": {"workspace": workspace},
        "log": {"level": "INFO", "output": "stdout"},
        "embedding": {
            "dense": {
                "api_base": api_base,
                "api_key": api_key,
                "provider": "openai",
                "dimension": embedding_dimension,
                "model": embedding_model,
            },
            "max_concurrent": embedding_max_concurrent,
        },
        "vlm": {
            "api_base": api_base,
            "api_key": api_key,
            "provider": "openai",
            "model": vlm_model,
            "max_concurrent": vlm_max_concurrent,
        },
    }

    cli_conf = {
        "url": f"http://{host}:{port}",
        "timeout": timeout,
        "output": "table",
    }

    ov_conf.write_text(json.dumps(server_conf, ensure_ascii=False, indent=2), encoding="utf-8")
    ovcli_conf.write_text(json.dumps(cli_conf, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "ov_conf_path": str(ov_conf),
        "ovcli_conf_path": str(ovcli_conf),
        "openviking_url": f"http://{host}:{port}",
        "timeout": timeout,
        "default_topk": int(cfg.get("query", {}).get("default_topk", 5)),
        "ui_basic_port": int(cfg.get("ui", {}).get("basic_port", 7860)),
        "ui_plus_port": int(cfg.get("ui", {}).get("plus_port", 7861)),
    }


if __name__ == "__main__":
    runtime = ensure_runtime_configs()
    print(json.dumps(runtime, ensure_ascii=False, indent=2))
