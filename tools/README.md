# tools/

Tool 实现。每个 tool 有两套绑定：
- **real** — 生产环境（与实际 API、CAN 总线等交互）
- **mock** — sandbox（确定性，场景驱动）

两者实现相同的 `BaseTool` 接口。Tool Registry 在启动时根据 `VOICE_VBC_TRANSPORT` / 环境变量决定加载哪个。Agent 代码永远感知不到差异。

## 结构

```
tools/
├── <category>/                    # 如 nav_tools, vehicle_tools
│   ├── __init__.py                # 分类包 + registry 钩子
│   ├── registry.py                # `register(registry)` — 注册本分类所有 tool
│   ├── <tool_name>.py             # 路由器 — 导入时选择 real 或 mock
│   ├── <tool_name>_real.py        # real 实现（Phase 0 为骨架）
│   ├── <tool_name>_mock.py        # mock 实现（Phase 0 为骨架）
│   └── tests/
│       └── test_<tool_name>.py    # 覆盖两个实现的契约测试
```

## 命名

- Tool id 格式为 `<category>.<name>`，如 `nav.find_poi`、`vehicle.window_set`。
- Python 模块名为 snake_case，与 tool 名称匹配。
- 分类与 agent 范围对应：`nav_tools`、`vehicle_tools`、`music_tools`、`wiki_tools`、`memory_tools`、`manual_tools`。

## 规则

1. Tool **无状态**。状态通过 `ToolContext.state` 或 `ToolCall.arguments` 传入。
2. Tool **不为 tool 级失败抛异常** — 返回带非 OK 状态的 `ToolResult`。
   仅基础设施故障（格式错误调用、依赖不可达）可以冒泡。
3. Mock 实现必须 **确定性**。不允许无 seed 的 `random`，不允许 `time.now()`。
4. Tool 级 `latency_budget_ms` 对 planner 仅为信息参考；registry 在 `call.wall_ms` 处强制截断。
5. Real 和 mock 必须有 **相同的 ToolSpec**。行为差异属于场景 payload，而非 spec。

参见 `nav_tools/find_poi.py` 了解规范模板。
