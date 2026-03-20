# 仓库上传清单（最小可运行网页查询版）

## 1. 必须上传

- .gitignore
- project_config.example.json
- repo_runtime.py
- run_server.ps1
- ui_server_v2.py
- ov_workspace/
- README.md

## 1.1 建议一起上传

- ask_uri.py

说明：
- `ask_uri.py` 不是网页运行的硬依赖，但很适合作为命令行自检工具
- `export_ovpack.py`、`import_ovpack.py`、`export_vectors.py`、`import_vectors.py`、`cloud_setup.py` 都不是“让别人打开网页查询”的必需文件

## 2. 不要上传（或保持占位）

- 真实 API Key（不要提交 project_config.json）
- .runtime_openviking/ 下生成的运行时配置
- 临时日志文件
- .venv/
- .cache/
- .vscode/
- __pycache__/
- temp_repos/
- `ov_workspace/**/*.zip`
- `ov_workspace/**/LOCK`
- `ov_workspace/**/LOG`
- `ov_workspace/**/LOG.old`

## 2.1 数据发布建议

- 这次以 `ov_workspace/` 作为直接分发数据源，不再依赖 ovpack 导入
- 推荐保留：
   - `ov_workspace/vectordb/context/`
   - `ov_workspace/viking/default/resources/`
- 推荐忽略重复压缩包与数据库运行态文件，尽量减小仓库体积

## 3. 使用者开箱步骤（只改一个文件）

1. 复制并编辑 project_config.json
   - `Copy-Item .\project_config.example.json .\project_config.json`
   - 只需填写 api.api_key
   - 可按需调整模型、端口、并发
2. 启动服务
   - powershell -ExecutionPolicy Bypass -File .\\run_server.ps1
3. 查询方式
   - 升级页面：python ui_server_v2.py -> http://127.0.0.1:7861
   - （可选）命令行自检：python ask_uri.py "应用如何管理窗口" --topk 3

## 4. 关键约束

- 本项目采用云 embedding，必须有可用 API Key
- 用户无需改动 ~/.openviking，脚本会自动根据 project_config.json 生成运行时配置
- `project_config.json` 中的 `openviking.workspace` 应保持为 `./ov_workspace`
- 对“别人本地能打开网页并查询”的目标来说，上面的“必须上传”列表已经足够
