---
description: 将线上 trace 转为可复现的 badcase 场景 + eval 条目
argument-hint: <trace-id>
---

获取线上 trace `$ARGUMENTS` 并转化为：
1. `sandbox/scenarios/badcase/` 下的确定性 sandbox 场景
2. `eval/datasets/badcase/` 下的 eval 条目
3. （可选）回归测试

步骤：
1. 从 Langfuse 获取 trace：`uv run python -m eval.badcase_miner.fetch --trace $ARGUMENTS`。
2. 提取：用户语音、初始状态、已调用的 tool、最终回复。
3. 询问我：
   - 出了什么问题？（分类：wrong_intent / wrong_tool / bad_reply / timeout / other）
   - 预期行为是什么？
4. 生成 `sandbox/scenarios/badcase/$ARGUMENTS.yaml`：
   - 使用真实用户 turn 作为脚本
   - 将状态快照为初始状态
   - 用录制的 payload 替换真实 tool 响应为 `mock`（确保回放确定性）
   - 添加针对 *预期* 行为（而非 bug 行为）的断言
5. 生成 `eval/datasets/badcase/$ARGUMENTS.jsonl` 条目，包含 `{trace_id, category, expected, notes}`。
6. 在 sandbox 中运行该场景。它 **应该** 失败（因为 bug 尚未修复）。确认它因预期原因失败。
7. 提醒我在修复 PR 中链接此场景。
