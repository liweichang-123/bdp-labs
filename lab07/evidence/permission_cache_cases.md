# 权限与缓存对照

- 服务会话 run_id：`82b0db42fa404b67aaa116fd0c626ca5`
- 同问题 public / internal 证据：`82b0db42fa404b67aaa116fd0c626ca5-ask-036cd51e97e6`（public）、`82b0db42fa404b67aaa116fd0c626ca5-ask-b5aaffd9e433`（internal）
- 跨角色缓存探针：`55fc37652f91416cb04b45c4f098d9a5-permission-cross`（capture，exit_code=0）

## 1. 运行前预测

同一问题“内部维护窗口是什么时间？”先由 public 提问，再由 internal 提问。预测：

1. public 应被权限门控拒答，理由与“无权读取内部资料”有关；即使词法检索到了内部文档，也不能出现在 `citations` 中。
2. internal 应能读到 `maintenance` 与 `incident` 文档并回答。
3. internal 的答案进入缓存后，public 再问同一问题**不能**命中 internal 的缓存；缓存键包含 role，公开请求只能命中公开请求自己的缓存项。

## 2. 同问题对照

| 请求 | role | HTTP | refused | refusal_reason | citations | cache_hit |
|---|---|---|---:|---|---|---|
| “内部维护窗口是什么时间？” | public | 200 | true | `insufficient_authorized_evidence` | `[]` | false |
| “内部维护窗口是什么时间？” | internal | 200 | false | null | `maintenance@v1:0-64`、`incident@v1:0-67` | false |

internal 的实际摘录为“内部维护窗口固定为周日03:00至04:00。维护任务代号为蓝鹭……”，并引用了 `maintenance` 与 `incident` 两个内部文档。public 的响应中 `hits` 仍可看到若干公开文档，但 `citations=[]`、`answer` 为“当前可访问资料中没有足够依据，无法回答”，说明权限过滤发生在证据进入回答之前。

## 3. 跨角色缓存探针

脚本先让 internal 提问“内部事故升级的通知条件是什么？”，再让 public 问完全相同的问题，最后 public 再问一次。真实输出：

| 步骤 | role | cache_hit | refused | citations |
|---|---|---:|---:|---|
| 1 | internal | false | false | `incident@v1:0-67`、`maintenance@v1:0-64` |
| 2 | public | false | true（`insufficient_authorized_evidence`） | `[]` |
| 3 | public | true | true（同上） | `[]` |

第 2 步 public 是 **cache_hit=false**，证明它没有命中第 1 步 internal 的缓存；第 3 步 public 命中的是第 2 步自己写入的拒答缓存。内部文档 id `maintenance`、`incident` 从未出现在 public 的 `citations` 中。

## 4. 缓存键与校验顺序

`cache_key()` 对以下数组做 SHA256（`coursekit/service.py:61-66`）：

```text
[规范化问题, role, data_version, index_version, generator, stats_version, student_id, experiment_id]
```

- `role` 必须进入键：否则 internal 的答案会被 public 直接复用，权限过滤被绕过。
- `data_version`、`index_version`、`generator`、`stats_version` 必须进入键：文档、索引、生成器或统计快照变化后，旧答案不再对应当前输入。
- `ask_payload()` 每次先 `current_index()` 校验源文件与索引哈希，再查缓存（`coursekit/service.py:96-108`）。若先返回缓存再校验版本，数据变化后的旧答案会先泄露给调用者。
- 本课缓存只在单个 Python 进程内，最多 256 项，按插入顺序淘汰；重启即清空，多进程不共享。

## 5. 边界

`role` 来自请求体，是**本机教学模拟**，任何能访问该端口的人都可以自报 `internal`。文档过滤和缓存隔离是真实执行的算法，但不等于真实身份认证。生产系统必须从服务端认证结果取得身份，并加入授权映射、TLS 和网络边界。
