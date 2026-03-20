import json
from pathlib import Path


PROJECT_CONFIG = Path(__file__).resolve().parent / "project_config.json"


def prompt_with_default(label: str, default):
    value = input(f"{label} [{default}]: ").strip()
    return value if value else default


def main():
    if not PROJECT_CONFIG.exists():
        raise SystemExit(f"Missing {PROJECT_CONFIG}. Please keep project_config.json in repo root.")

    cfg = json.loads(PROJECT_CONFIG.read_text(encoding="utf-8"))

    print("=== OpenViking Cloud Setup (single config file) ===")
    print(f"Config file: {PROJECT_CONFIG}")

    api_key = input("SiliconFlow API Key: ").strip()
    if api_key:
        cfg["api"]["api_key"] = api_key

    cfg["api"]["api_base"] = prompt_with_default("API Base", cfg["api"].get("api_base", "https://api.siliconflow.cn/v1"))
    cfg["models"]["embedding_model"] = prompt_with_default("Embedding Model", cfg["models"].get("embedding_model", "Qwen/Qwen3-Embedding-8B"))
    cfg["models"]["embedding_dimension"] = int(prompt_with_default("Embedding Dimension", cfg["models"].get("embedding_dimension", 1024)))
    cfg["models"]["vlm_model"] = prompt_with_default("VLM Model", cfg["models"].get("vlm_model", "Pro/zai-org/GLM-4.7"))

    cfg["openviking"]["host"] = prompt_with_default("OpenViking Host", cfg["openviking"].get("host", "127.0.0.1"))
    cfg["openviking"]["port"] = int(prompt_with_default("OpenViking Port", cfg["openviking"].get("port", 1933)))
    cfg["openviking"]["workspace"] = prompt_with_default("Workspace Path", cfg["openviking"].get("workspace", "./ov_workspace"))

    cfg["ui"]["basic_port"] = int(prompt_with_default("UI Basic Port", cfg["ui"].get("basic_port", 7860)))
    cfg["ui"]["plus_port"] = int(prompt_with_default("UI Plus Port", cfg["ui"].get("plus_port", 7861)))

    PROJECT_CONFIG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\nSaved config:")
    print(f"- {PROJECT_CONFIG}")
    print("\nNext:")
    print("1) powershell -ExecutionPolicy Bypass -File .\\run_server.ps1")
    print("2) python ask_uri.py \"应用如何管理窗口\" --topk 3")


if __name__ == "__main__":
    main()
