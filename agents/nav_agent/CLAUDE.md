# agents/nav-agent — 范围指南

## 职责

导航。简单请求（"去天安门"）和复杂请求（"先接娃，再去机场，避开收费"）。多轮消歧（"你说的望京是望京SOHO还是望京西地铁站?"）。

## 延迟预算

- 简单路线规划：≤ 350 ms（tool 调用 + 组合摘要）
- 复杂路线规划：≤ 800 ms；可流式返回部分答案

## Tool 订阅（初始）

参见 `tools_menu.py`。候选：`find_poi`、`route_plan`、`route_alternatives`、`eta_calc`、`via_point_add`、`traffic_probe`。

## 禁止行为

- 返回用户未确认的目的地。遇到歧义时，设置 `status=CLARIFICATION_NEEDED` 并填充 `clarification_question`。
- 调用 music / vehicle tool（保持在自身范围内）。
