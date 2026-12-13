# 部署状态与运行边界

- 采集时间：2026-12-14 07:19（本机），服务会话 run_id：`b43a20a17f3841b3a7b8bac5c819646a`
- 操作系统：Windows 11 10.0.26200 x64；Python 3.12.10；CPU：Intel Core i7-14650HX；内存约 16 GB
- 课程根目录：`C:\Users\Administrator\Desktop\BDP-main\BDP-main`
- 解释器：`C:\Users\Administrator\Desktop\BDP-main\BDP-main\.venv\Scripts\python.exe`

## 1. 进程、地址与端口

启动命令（在课程根目录）：

```powershell
$env:PYTHONUTF8 = '1'
$env:BDP_EXPERIMENT_ID = '07'
.\.venv\Scripts\python.exe -m uvicorn coursekit.service:app --host 127.0.0.1 --port 8000
```

实际进程与监听：

```text
INFO:     Started server process [7328]
INFO:     Uvicorn running on http://127.0.0.1:8000
TCP    127.0.0.1:8000    0.0.0.0:0    LISTENING    7328
```

- 进程：Uvicorn 进程 PID 7328，加载 `coursekit.service:app`。
- 地址：只绑定 `127.0.0.1`，不对外开放；没有使用公网地址。
- 端口：8000。
- 终端 A 保持服务运行；终端 B 发请求。关闭浏览器不会停止终端 A 的服务。

## 2. 路由与请求体

| 路由 | 方法 | 作用 | 本次实测 |
|---|---|---|---|
| `/health` | GET | 校验源文档、索引与统计快照哈希 | 200，status=ready |
| `/ask` | POST | 检索/摘录或固定统计工具 | 200；非法 role 为 422 |
| `/stats` | GET | 读取统计快照 | 200 |
| `/metrics` | GET | 当前进程累计请求、错误、p50/p95 | 200 |
| `/docs` | GET | FastAPI 接口文档（带身份栏） | 200 |
| `/evidence` | GET | 真实 HTTP 证据页 | 200 |

`/ask` 请求体为 `{"question": str, "role": "public"|"internal"}`；`question` 长度 1—1000，`role` 只能是两个固定值。

## 3. 路径与数据

- 未设置 `BDP_ROOT`，`coursekit/common.py` 使用默认课程根目录：`Path(__file__).resolve().parent.parent`。
- 知识索引：`data/indexes/knowledge.json`，index_version=`e6a6b9a795a122df0ffa6598e7e4a1bd7de93ab3a08c29f1f0dfb50f6c69c5eb`。
- 统计快照：`data/gold/realtime_service.json`，SHA256=`d9d4eb24264819b20d5e64a86138b075df3efb0664a677c7a507e9b6d9f5466c`。
- 证据目录：`outputs/lab07/evidence/`；测试结果：`outputs/lab07/load_test.json`。
- 容器路径说明：本次未运行 Docker 拓展。compose 设计把 `./data` 只读挂载到 `/workspace/data`，并设置 `BDP_ROOT=/workspace`；容器内不能使用 Windows 的 `C:\...` 绝对路径。原生路径的端口和路径已按本节记录。

## 4. 身份与安全边界

- 服务响应与 `/evidence` 页面的身份栏原生显示学号 2410311306、实验号 07、run_id。
- `authentication=simulated_role_loopback_only`：role 是请求体自报，仅适合本机教学，不是真实认证。
- 服务只监听回环地址；生产部署还需要服务端认证、授权映射、TLS、限流与持久化监控。
