# 缓存容量观察：256 → 2 → 256

- 观察运行：`2825020408f4473faec1259c5dd7cc99-cache-capacity`（capture，exit_code=0）
- 代码位置：`coursekit/service.py:117`，`if len(_CACHE) >= 256:` 临时改为 `>= 2`
- 恢复：观察完成后改回 256，并用新进程启动服务；最终 `changes/service.py.after` 第 117 行为 256

## 1. 运行前预测

缓存容量为 2，按 A、B、C、A 顺序提问三个不同问题。本课淘汰策略是 `_CACHE.pop(next(iter(_CACHE)))`，按**插入顺序**删除最早插入的键，而不是最近最少使用（LRU）。预测：

- A 插入，命中 false，缓存 {A}
- B 插入，命中 false，缓存 {A,B}
- C 插入时已满，删除最早插入的 A，缓存 {B,C}，命中 false
- A 再次插入，命中 false（A 已被 C 挤出），缓存 {C,A}

因此四次都应为 `cache_hit=false`，`cache_entries=2`。

## 2. 实际结果

真实输出：

```text
hit sequence A,B,C,A: [False, False, False, False]
cache_entries: 2
A,B,C,A ALL MISS: True
```

每次回答内容都仍正确：A 命中 quota/queue，B 命中 retention/upload，C 命中 budget/retention。容量变化只影响是否复用计算结果，不改变检索、权限、版本和答案内容。

## 3. 与 LRU 的区别

`A,B,C,A` 这个序列在 FIFO 和 LRU 下都会让 A 被 C 挤出，所以它本身**不能**区分两种策略；能区分的是代码和另一个序列。例如 `A,B,A,C,A`：

- 插入顺序淘汰：A、B 插入；A 命中但不改变插入顺序；C 插入时删除最早的 A；最后一次 A 未命中，序列为 `F,F,T,F,F`。
- LRU：A 第二次访问会刷新其最近使用时间，C 插入时删除 B；最后一次 A 仍命中，序列为 `F,F,T,F,T`。

本实验按手册执行的是 `A,B,C,A`，结论来自实际命中序列和 `next(iter(_CACHE))` 的代码行为：本课是插入顺序淘汰，不是 LRU。

## 4. 恢复与最终条件

观察后把 `>= 2` 改回 `>= 256`，重启服务。最终提交的 20 请求运行在新进程、容量 256、固定短语扩展已生效的条件下完成，`cache_entries=2`（本次只用到两个不同问题），`cache_hit_rate=0.9`。容量改动不进入提交 diff；本章唯一必交代码 diff 是固定统计短语白名单扩展。
