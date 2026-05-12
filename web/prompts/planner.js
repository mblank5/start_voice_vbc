// web/prompts/planner.js
//
// Planner / Composer prompt 常量，源自仓库里
// packages/prompts/templates/system_agent/planner.v1.yaml
// 的中文版。纯 ES 模块，供 app.js 直接 import。
//
// 维护约定：如果 YAML 升级了 prompt，请同步升 PROMPT_VERSION 并保持字段一致。

export const PROMPT_VERSION = '1.0.0';

// 可用 Agent 列表 —— 给 planner 的硬列表，不能编造 agent_id。
// 与仓库 agents/ 目录下的 nav / vehicle / music 对齐。
export const AVAILABLE_AGENTS = [
  'nav - 导航Agent（找 POI、规划路线）',
  'vehicle - 车控Agent（开关窗、空调、锁门）',
  'music - 音乐Agent（搜索、播放、下一首、暂停）',
].join('\n');

// Planner system prompt。格式化 YAML 里的 template 字段，{xxx} 占位符交给 JS 渲染。
export function buildPlannerMessages({
  userUtterance,
  vehicleSummary,
  personaStyle = '',
  recentTurns = '',
}) {
  const systemText = '只输出 JSON 对象，不要任何解释文字。';
  const userText =
    `你是车载语音助手的规划器。${personaStyle}\n\n` +
    `规则：\n` +
    `- 简要思考，然后生成一个 JSON 对象，包含以下字段：\n` +
    `    "thought": 简短中文推理\n` +
    `    "actions": 列表，元素为 {"agent": <agent_id>, "utterance": <str>, "slots": <object>}\n` +
    `- 当用户请求跨越多个领域时，优先使用并行动作。\n` +
    `- 如果请求不明确，将 "actions" 设为 []，并在 "thought" 中写入澄清问题。\n` +
    `- 绝不编造 agent id；仅使用下方列出的。\n` +
    `- 每个循环的 action 总数 ≤ 3。\n\n` +
    `可用 Agent：\n${AVAILABLE_AGENTS}\n\n` +
    `车辆状态：\n${vehicleSummary}\n\n` +
    `最近对话：\n${recentTurns || '（无）'}\n\n` +
    `用户刚刚说了：${userUtterance}\n\n` +
    `仅回复 JSON 对象。无前言。`;

  return [
    { role: 'system', content: systemText },
    { role: 'user', content: userText },
  ];
}

// Composer system prompt：对齐 agents/system_agent/composer.py 的设计，
// 把多个 agent 的 observation 合成一句自然的中文回复。
export function buildComposerMessages({ userUtterance, observations }) {
  const obsText = observations.length ? observations.join('；') : '（无）';
  return [
    {
      role: 'system',
      content:
        '合成最终回复。根据以下观测结果，生成一句自然、简洁的中文车载语音助手回复，' +
        '不要复述用户原话，不要加额外提问，直接给结论或执行反馈。',
    },
    {
      role: 'user',
      content: `用户说：${userUtterance}\n观测结果：${obsText}`,
    },
  ];
}
