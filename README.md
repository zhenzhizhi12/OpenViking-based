# CangjieOV 最小可运行包（Web 查询版）

这份仓库是一个最小交付版本：
- 打开网页就能提问
- 能看到命中的文档结果
- 能点开结果并预览 Markdown 内容
- 仓库自带可查询的数据目录，无需再额外导入
- 
<img width="1232" height="953" alt="微信图片_20260319110313_392_63" src="https://github.com/user-attachments/assets/9499066b-a09f-49d5-ac08-9aec31388e84" />

如果你是第一次接触 OpenViking，不用担心，这份 README 按“最少步骤可跑通”来写。

## 1. 你将得到什么

- 一个本地 OpenViking 服务（用于查询）
- 一个 Web 页面（`ui_server_v2.py`）用于提问和查看结果
- 一个已经放在仓库里的数据目录：`ov_workspace`

## 2. 当前知识范围（请先看这段）

当前只提取并导入了 HarmonyOS Cangjie 文档中的：
- `HarmonyOS_Cangjie/zh-cn/application-dev`

这意味着：
- 能问：应用开发相关主题（UI/ArkUI、窗口、网络、数据库、安全、媒体、设备能力等）
- 不建议问：`application-dev` 之外的内容（例如编译器实现细节、其他仓颉仓库源码设计、非该目录文档）

## 3. 使用流程（Windows）

建议 Python 3.10+。

1. 创建并进入虚拟环境：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. 安装依赖：

```powershell
python -m pip install -U pip
python -m pip install openviking
```

3. 复制示例配置：

```powershell
Copy-Item .\project_config.example.json .\project_config.json
```

4. 打开 `project_config.json`，至少填写：
- `api.api_key`

其他参数（模型、端口、并发）先保持默认即可。
- `openviking.workspace` 保持默认值 `./ov_workspace`，不要改掉

5. 在仓库根目录启动 OpenViking 服务：

```powershell
powershell -ExecutionPolicy Bypass -File .\run_server.ps1
```

看到服务启动后，保持这个终端不要关闭。

6. 新开一个终端，重新进入同一个虚拟环境后启动网页：

```powershell
.\.venv\Scripts\Activate.ps1
python .\ui_server_v2.py
```

7. 浏览器打开：
- `http://127.0.0.1:7861`

如果想先验证后端是否正常，可以先执行：

```powershell
.\.venv\Scripts\Activate.ps1
python .\ask_uri.py "应用如何管理窗口" --topk 3
```

你可以：
- 输入自然语言问题
- 调整 TopK
- 点击左侧结果，在右侧查看 Markdown 原文

本仓库已经直接包含 `ov_workspace`，不需要额外执行导入步骤。

## 4. 建议提问示例

这些问题通常命中较好：

- 应用如何管理窗口？
- 如何创建button组件？
- ArkUI 组件生命周期怎么处理？
- 如何发起 HTTP 请求？
- 数据库存储有哪些方案？
- 加密和安全能力怎么用？
- 媒体资源或图像处理怎么做？

## 5. 当前仓库里实际包含什么数据

当前仓库直接带了一个可运行的 `ov_workspace`，核心内容是：
- `ov_workspace/viking/default/resources/application-dev`：文档资源树
- `ov_workspace/vectordb/context`：向量数据库内容

## 6. 常见问题

1. 查询报鉴权错误
- 检查 `project_config.json` 的 `api.api_key` 是否正确、是否有可用额度。

2. 页面打开了但查询失败
- 确认 `run_server.ps1` 启动的服务仍在运行。
- 确认 `project_config.json` 里的端口与实际一致。

3. 想先用命令行验证服务是否正常
- 可以执行：

```powershell
python .\ask_uri.py "应用如何管理窗口" --topk 3
```
