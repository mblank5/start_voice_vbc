---
description: 在 sandbox/scenarios/ 下创建新的 sandbox 场景 YAML
argument-hint: <scenario-slug>
---

在 `sandbox/scenarios/$ARGUMENTS.yaml` 创建新的 sandbox 场景。

交互式询问我：
1. **意图** — 此场景测试什么用户目标？（一句话）
2. **初始车辆状态** — 车速、档位、位置（经纬度或命名地点）、空调等。如果我跳过则使用合理默认值。
3. **用户 turn** — 模拟用户将依次说出的语句列表。
4. **预期 agent 行为** — 每个 turn 一行描述应该发生什么。（如 "规划经 A10 的路线"、"车窗降低 50%"、"就哪个张三发起确认"）
5. **脚本化事件**（可选）— 运行期间注入的外部事件（油量低、交通拥堵、来电）。
6. **断言**（可选）— 机器可检查的断言（调用了 tool X 参数为 Y、最终 TTS 包含 Z）。

然后：
1. 根据 `sandbox/scenarios/_schema.yaml` 校验 YAML。
2. 写入文件。
3. 运行一次：`uv run python -m sandbox.runtime --scenario sandbox/scenarios/$ARGUMENTS.yaml --dry-run`。
4. 展示 trace 摘要。

规则：
- 每个场景 **必须** 确定性。禁止 clock-now，禁止无 seed 的 random。
- 如果提供了断言，它们将自动成为 CI 门禁。
