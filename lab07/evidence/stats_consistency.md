# 统计一致性核对（/stats、固定工具、磁盘汇总）

- 证据运行：`594e1666b675486288622d2b98c5a0b4-stats-consistency`（capture，stage=stats-consistency）
- 服务会话 run_id：`82b0db42fa404b67aaa116fd0c626ca5`
- 核对时间：2026-12-13T23:18:39Z（本机 2026-12-14 07:18）
- 输入文件：`data/gold/realtime_service.json`
- 知识索引：`data/indexes/knowledge.json`，index_version=`e6a6b9a795a122df0ffa6598e7e4a1bd7de93ab3a08c29f1f0dfb50f6c69c5eb`

## 1. 三处读取

| 来源 | 命令/路由 | data_version（SHA256） | rows |
|---|---|---|---|
| HTTP 统计接口 | `GET /stats` | `d9d4eb24264819b20d5e64a86138b075df3efb0664a677c7a507e9b6d9f5466c` | assistant 14009 / batch 2023 / search 3970 |
| 固定统计工具 | `POST /ask`，question=`查询实时服务统计` | `d9d4eb24264819b20d5e64a86138b075df3efb0664a677c7a507e9b6d9f5466c` | 同上 |
| 磁盘汇总文件 | `data/gold/realtime_service.json` 字节 SHA256 | `d9d4eb24264819b20d5e64a86138b075df3efb0664a677c7a507e9b6d9f5466c` | 同上 |

`rows` 的三个服务与计数：

| service | requests | input_tokens | output_tokens |
|---|---:|---:|---:|
| assistant | 14009 | 12633388 | 4310320 |
| batch | 2023 | 1816567 | 616515 |
| search | 3970 | 3568992 | 1219714 |

## 2. 核对结果

capture 脚本输出 `checks`：

```json
{"ask_vs_stats_hash": true, "ask_vs_stats_rows": true, "index_version_same": true,
 "stats_vs_disk_hash": true, "stats_vs_disk_rows": true}
CONSISTENT: True
```

- `/stats` 的 `data_version` 等于磁盘文件字节的 SHA256，说明统计口径就是该文件，不是模型临时生成。
- 固定工具响应与 `/stats` 的 `data_version`、`rows`、`index_version` 完全相同。
- 固定工具本次 `cache_hit=true`：同一固定短语已在服务进程内回答过；缓存键还包含统计文件的 SHA256，统计文件变化会使旧缓存失效。
- `/health` 返回的 `data_version=386bb12fb56fb2ed0e7e503fb640b73a497ebc04f72a31a152aa82cee0f5b47b` 是**知识索引源文档**的 SHA256，与统计文件的 `d9d4eb...` 不是同一对象，报告不能混用这两个版本。

## 3. 结论

统计数字来自实验 04 生成的增量汇总文件，经固定只读工具 `service_stats` 读取；服务没有让生成模型猜数字。健康检查中的版本用于校验知识索引，统计接口中的版本用于校验统计快照，两者单位与对象不同。
