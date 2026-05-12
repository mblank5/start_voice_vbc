// web/app.js
//
// 浏览器端"迷你 System Agent"：
//   1. 取用户输入
//   2. 调 LongCat（planner prompt）→ 解析 JSON 计划
//   3. 串行跑 plan.actions 里每个 agent（对应 mock_tools.js 里的逻辑）
//   4. 所有 observation 拼起来再调一次 LongCat（composer prompt）→ 最终回复
//   5. 渲染到聊天窗 + 侧边栏状态 + 调试面板
//
// 和 sandbox/mock_llm.py + agents/system_agent/ 的结构对齐，只是把
// Python 的 async ReAct executor 换成了浏览器里的顺序执行。

import { buildPlannerMessages, buildComposerMessages } from './prompts/planner.js';
import { dispatchAgent, getVehicleState, resetVehicleState } from './tools/mock_tools.js';

// ──────────────────────────────────────────────────────────────────────────
// 常量 / 存储
// ──────────────────────────────────────────────────────────────────────────

const DEFAULT_BASE_URL = 'https://api.longcat.chat/openai';
const DEFAULT_MODEL = 'LongCat-Flash-Chat-2602-Exp';
const LS_KEY_API = 'voice_vbc_longcat_api_key';
const LS_KEY_MODEL = 'voice_vbc_longcat_model';
const LS_KEY_BASE = 'voice_vbc_longcat_base_url';

const MAX_RECENT_TURNS = 4;

// ──────────────────────────────────────────────────────────────────────────
// DOM 引用（DOMContentLoaded 后赋值）
// ──────────────────────────────────────────────────────────────────────────

const el = {};
const conversation = []; // { role: 'user'|'assistant', content: string }

function $(id) { return document.getElementById(id); }

// ──────────────────────────────────────────────────────────────────────────
// 本地存储
// ──────────────────────────────────────────────────────────────────────────

function loadSettings() {
  el.apiKey.value = localStorage.getItem(LS_KEY_API) || '';
  el.model.value = localStorage.getItem(LS_KEY_MODEL) || DEFAULT_MODEL;
  el.baseUrl.value = localStorage.getItem(LS_KEY_BASE) || DEFAULT_BASE_URL;
}

function saveSettings() {
  localStorage.setItem(LS_KEY_API, el.apiKey.value.trim());
  localStorage.setItem(LS_KEY_MODEL, el.model.value.trim() || DEFAULT_MODEL);
  localStorage.setItem(LS_KEY_BASE, el.baseUrl.value.trim() || DEFAULT_BASE_URL);
  flash(el.saveBtn, '已保存 ✓');
}

// ──────────────────────────────────────────────────────────────────────────
// LongCat API
// ──────────────────────────────────────────────────────────────────────────

async function callLongCat(messages, { temperature = 0.3, maxTokens = 512, responseFormat = null } = {}) {
  const apiKey = (el.apiKey.value || '').trim();
  if (!apiKey) {
    throw new Error('请先在侧边栏填入 LongCat API Key（会保存在本地浏览器，不会上传）');
  }
  const baseUrl = (el.baseUrl.value || DEFAULT_BASE_URL).trim().replace(/\/+$/, '');
  const model = (el.model.value || DEFAULT_MODEL).trim();

  const body = {
    model,
    messages,
    stream: false,
    temperature,
    max_tokens: maxTokens,
  };
  if (responseFormat) body.response_format = responseFormat;

  const resp = await fetch(`${baseUrl}/v1/chat/completions`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${apiKey}`,
    },
    body: JSON.stringify(body),
  });

  if (!resp.ok) {
    const text = await resp.text().catch(() => '');
    throw new Error(`LongCat ${resp.status}: ${text || resp.statusText}`);
  }
  const data = await resp.json();
  const content = data?.choices?.[0]?.message?.content;
  if (typeof content !== 'string') {
    throw new Error('LongCat 响应结构异常：缺少 choices[0].message.content');
  }
  return content;
}

// ──────────────────────────────────────────────────────────────────────────
// JSON 鲁棒抽取（对齐 planner.py::_extract_json_object）
// ──────────────────────────────────────────────────────────────────────────

function extractJsonObject(text) {
  if (!text) return null;
  // 1) 优先 ```json ... ``` 或 ``` ... ```
  const fenceRe = /```(?:json)?\s*(\{[\s\S]*?\})\s*```/i;
  const m = text.match(fenceRe);
  if (m) return m[1];

  // 2) 扫第一个平衡的大括号
  let depth = 0;
  let start = -1;
  let inStr = false;
  let esc = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (inStr) {
      if (esc) esc = false;
      else if (ch === '\\') esc = true;
      else if (ch === '"') inStr = false;
      continue;
    }
    if (ch === '"') { inStr = true; continue; }
    if (ch === '{') { if (depth === 0) start = i; depth++; }
    else if (ch === '}') {
      depth--;
      if (depth === 0 && start >= 0) return text.slice(start, i + 1);
    }
  }
  return null;
}

function parsePlan(rawText) {
  const payload = extractJsonObject(rawText);
  if (!payload) return { thought: 'JSON解析失败（未找到对象）', actions: [], _raw: rawText };
  try {
    const data = JSON.parse(payload);
    const thought = typeof data.thought === 'string' ? data.thought : '';
    const actionsRaw = Array.isArray(data.actions) ? data.actions : [];
    const actions = [];
    for (const a of actionsRaw) {
      if (!a || typeof a !== 'object') continue;
      const agent = String(a.agent || '').trim();
      if (!agent) continue;
      actions.push({
        agent,
        utterance: typeof a.utterance === 'string' ? a.utterance : '',
        slots: (a.slots && typeof a.slots === 'object' && !Array.isArray(a.slots)) ? a.slots : {},
      });
    }
    return { thought, actions, _raw: rawText };
  } catch (e) {
    return { thought: `JSON解析失败: ${e.message}`, actions: [], _raw: rawText };
  }
}

// ──────────────────────────────────────────────────────────────────────────
// 一轮对话：plan → dispatch → compose
// ──────────────────────────────────────────────────────────────────────────

function buildVehicleSummary() {
  const s = getVehicleState();
  return (
    `档位=${s.gear}, ` +
    `位置=(${s.location.lat.toFixed(4)},${s.location.lng.toFixed(4)}), ` +
    `速度=${s.location.speed_kmh}km/h, ` +
    `电量=${s.battery_pct}%, ` +
    `音乐=${s.music.playing ? `播放中《${s.music.playing}》` : '未播放'}`
  );
}

function buildRecentTurns() {
  const recent = conversation.slice(-MAX_RECENT_TURNS * 2);
  return recent.map(m => `${m.role === 'user' ? '用户' : '助手'}：${m.content}`).join('\n');
}

async function handleUserTurn(userText) {
  appendChat('user', userText);
  conversation.push({ role: 'user', content: userText });

  setBusy(true);
  const loadingId = appendChat('assistant', '……思考中', { pending: true });

  const trace = { userText, plan: null, observations: [], reply: null, error: null };

  try {
    // 1) Planner
    const plannerMsgs = buildPlannerMessages({
      userUtterance: userText,
      vehicleSummary: buildVehicleSummary(),
      recentTurns: buildRecentTurns(),
    });
    const rawPlan = await callLongCat(plannerMsgs, {
      temperature: 0.3,
      maxTokens: 512,
      responseFormat: { type: 'json_object' },
    });
    const plan = parsePlan(rawPlan);
    trace.plan = plan;

    // 2) Dispatch（串行即可）
    const agentResponses = [];
    const observations = [];
    if (plan.actions.length === 0) {
      // 没有 action：把 thought 当澄清问题直接返回
      const ask = plan.thought || '请再说具体一点';
      updatePendingChat(loadingId, ask);
      conversation.push({ role: 'assistant', content: ask });
      trace.reply = ask;
      renderDebug(trace);
      renderVehicleState();
      return;
    }
    for (const action of plan.actions) {
      const resp = await dispatchAgent(action);
      agentResponses.push(resp);
      trace.observations.push(resp);
      if (resp.summary) observations.push(resp.summary);
    }

    // 3) 如果有 clarify/refused/ok false，有时可以直接返回不走 composer
    const hasClarify = agentResponses.some(r => r.clarify);
    const hasRefused = agentResponses.some(r => r.refused);
    let reply;
    if (hasClarify || hasRefused) {
      // 把所有 summary 拼起来即可 —— 带澄清/安全拒绝时没必要再 LLM 一次
      reply = observations.length ? observations.join('；') : '请再说具体一点';
    } else if (observations.length === 0) {
      reply = '抱歉，我没有找到相关信息，请再说一次。';
    } else {
      // 4) Composer
      const composerMsgs = buildComposerMessages({ userUtterance: userText, observations });
      const rawReply = await callLongCat(composerMsgs, { temperature: 0.5, maxTokens: 256 });
      reply = rawReply.trim();
      if (!reply) reply = observations.join('。') + '。';
    }

    updatePendingChat(loadingId, reply);
    conversation.push({ role: 'assistant', content: reply });
    trace.reply = reply;
  } catch (e) {
    console.error(e);
    trace.error = e.message || String(e);
    const errMsg = `❌ 出错：${trace.error}`;
    updatePendingChat(loadingId, errMsg);
    conversation.push({ role: 'assistant', content: errMsg });
  } finally {
    renderDebug(trace);
    renderVehicleState();
    setBusy(false);
    el.input.focus();
  }
}

// ──────────────────────────────────────────────────────────────────────────
// UI 渲染
// ──────────────────────────────────────────────────────────────────────────

let msgCounter = 0;

function appendChat(role, content, { pending = false } = {}) {
  const id = `m${++msgCounter}`;
  const wrap = document.createElement('div');
  wrap.className = `msg msg-${role}${pending ? ' msg-pending' : ''}`;
  wrap.id = id;
  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.textContent = content;
  wrap.appendChild(bubble);
  el.chat.appendChild(wrap);
  el.chat.scrollTop = el.chat.scrollHeight;
  return id;
}

function updatePendingChat(id, content) {
  const node = document.getElementById(id);
  if (!node) return;
  node.classList.remove('msg-pending');
  const bubble = node.querySelector('.bubble');
  if (bubble) bubble.textContent = content;
  el.chat.scrollTop = el.chat.scrollHeight;
}

function renderVehicleState() {
  const s = getVehicleState();
  const rows = [
    ['档位', s.gear],
    ['车速', `${s.location.speed_kmh} km/h`],
    ['位置', `${s.location.lat.toFixed(4)}, ${s.location.lng.toFixed(4)}`],
    ['电量', `${s.battery_pct}%`],
    ['车窗 FL/FR/RL/RR', `${s.windows.FL}/${s.windows.FR}/${s.windows.RL}/${s.windows.RR}%`],
    ['空调', s.hvac.on ? `开 · ${s.hvac.temperature_c}°C` : '关'],
    ['车门', s.doors.locked ? '已锁' : '未锁'],
    ['音乐', s.music.playing ? `《${s.music.playing}》` : '未播放'],
  ];
  el.state.innerHTML = rows.map(([k, v]) =>
    `<div class="state-row"><span class="state-key">${k}</span><span class="state-val">${escapeHtml(String(v))}</span></div>`
  ).join('');
}

function renderDebug(trace) {
  const plan = trace.plan || { thought: '', actions: [] };
  const parts = [];
  parts.push(`<details open><summary>Thought</summary><pre>${escapeHtml(plan.thought || '(空)')}</pre></details>`);
  parts.push(`<details><summary>Actions (${plan.actions.length})</summary><pre>${escapeHtml(JSON.stringify(plan.actions, null, 2))}</pre></details>`);
  parts.push(`<details><summary>Observations (${trace.observations.length})</summary><pre>${escapeHtml(JSON.stringify(trace.observations, null, 2))}</pre></details>`);
  if (plan._raw) {
    parts.push(`<details><summary>Raw planner response</summary><pre>${escapeHtml(plan._raw)}</pre></details>`);
  }
  if (trace.error) {
    parts.push(`<details open><summary>Error</summary><pre>${escapeHtml(trace.error)}</pre></details>`);
  }
  el.debug.innerHTML = parts.join('');
}

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, ch => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  }[ch]));
}

function setBusy(busy) {
  el.sendBtn.disabled = busy;
  el.input.disabled = busy;
  el.sendBtn.textContent = busy ? '发送中…' : '发送';
  for (const btn of el.suggestions.querySelectorAll('button')) btn.disabled = busy;
}

function flash(node, text) {
  const orig = node.textContent;
  node.textContent = text;
  setTimeout(() => { node.textContent = orig; }, 1200);
}

// ──────────────────────────────────────────────────────────────────────────
// 事件绑定
// ──────────────────────────────────────────────────────────────────────────

function send() {
  const text = el.input.value.trim();
  if (!text) return;
  el.input.value = '';
  handleUserTurn(text);
}

function clearConversation() {
  conversation.length = 0;
  el.chat.innerHTML = '';
  el.debug.innerHTML = '<div class="hint">暂无调试信息。</div>';
  resetVehicleState();
  renderVehicleState();
}

function init() {
  el.apiKey = $('apiKey');
  el.model = $('model');
  el.baseUrl = $('baseUrl');
  el.saveBtn = $('saveBtn');
  el.clearBtn = $('clearBtn');
  el.chat = $('chat');
  el.input = $('input');
  el.sendBtn = $('sendBtn');
  el.state = $('state');
  el.debug = $('debug');
  el.suggestions = $('suggestions');

  loadSettings();
  renderVehicleState();

  el.saveBtn.addEventListener('click', saveSettings);
  el.clearBtn.addEventListener('click', clearConversation);
  el.sendBtn.addEventListener('click', send);
  el.input.addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      send();
    }
  });
  el.suggestions.addEventListener('click', e => {
    const btn = e.target.closest('button[data-text]');
    if (!btn || btn.disabled) return;
    el.input.value = btn.dataset.text;
    send();
  });

  // localStorage 同步：当 apiKey 变化时即存
  el.apiKey.addEventListener('change', () => {
    localStorage.setItem(LS_KEY_API, el.apiKey.value.trim());
  });
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', init);
} else {
  init();
}
