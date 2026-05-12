// web/tools/mock_tools.js
//
// 浏览器版 mock tools —— 对齐仓库 tools/ 里的 Python mock，纯 JS，无网络。
// 每个 agent (nav / vehicle / music) 的动作通过 dispatchAgent 路由到对应的
// tool 实现，并返回 { ok, summary, output } 结构。
//
// 车辆状态保存在模块级 vehicleState 对象里；调用方可以通过 getVehicleState /
// setVehicleState 读/改，方便侧边栏实时显示。

const DEFAULT_STATE = Object.freeze({
  gear: 'D',
  location: { lat: 39.9042, lng: 116.4074, speed_kmh: 0 },
  battery_pct: 78,
  windows: { FL: 0, FR: 0, RL: 0, RR: 0 }, // 0 = 关闭, 100 = 全开
  hvac: { on: false, temperature_c: 22, ac_on: true },
  doors: { locked: true },
  music: { playing: null },
});

let vehicleState = structuredClone(DEFAULT_STATE);

export function getVehicleState() {
  return vehicleState;
}

export function resetVehicleState() {
  vehicleState = structuredClone(DEFAULT_STATE);
  return vehicleState;
}

// ──────────────────────────────────────────────────────────────────────────
// NAV tools
// ──────────────────────────────────────────────────────────────────────────

const POI_CORPUS = [
  { name: '天安门', address: '北京市东城区东长安街', lat: 39.9053, lng: 116.3915, distance_m: 5000 },
  { name: '北京南站', address: '北京市丰台区永外大街', lat: 39.8654, lng: 116.3785, distance_m: 12000 },
  { name: '首都机场', address: '北京市顺义区首都机场', lat: 40.0799, lng: 116.6031, distance_m: 28000 },
  { name: '人大附中', address: '北京市海淀区中关村大街', lat: 39.9790, lng: 116.3164, distance_m: 9000 },
  { name: '人大附小', address: '北京市海淀区蓝靛厂南路', lat: 39.9662, lng: 116.2881, distance_m: 11000 },
  { name: '家', address: '（预设家庭地址）', lat: 39.9000, lng: 116.4000, distance_m: 2000 },
];

function navFindPoi({ query }) {
  const q = String(query || '').trim();
  if (!q) return { ok: false, summary: '', error: '地点不能为空' };
  const hits = POI_CORPUS.filter(p => p.name.includes(q) || q.includes(p.name)).slice(0, 5);
  if (hits.length === 0) {
    return { ok: false, summary: `没有找到和"${q}"相关的地点`, output: { results: [] } };
  }
  const top = hits[0];
  const summary = `已找到${top.name}，地址：${top.address}，距离${top.distance_m}米`;
  return { ok: true, summary, output: { results: hits, top } };
}

// ──────────────────────────────────────────────────────────────────────────
// VEHICLE tools
// ──────────────────────────────────────────────────────────────────────────

const WINDOW_LABELS = {
  FL: '前左车窗',
  FR: '前右车窗',
  RL: '后左车窗',
  RR: '后右车窗',
  ALL: '所有车窗',
};

function vehicleWindowSet({ window, position_pct }) {
  const w = String(window || '').toUpperCase();
  if (!WINDOW_LABELS[w]) {
    return { ok: false, summary: '', error: `window 必须是 FL|FR|RL|RR|ALL，收到: ${w}` };
  }
  const pos = Number.isFinite(position_pct) ? position_pct : 100;
  if (pos < 0 || pos > 100) {
    return { ok: false, summary: '', error: 'position_pct 必须在 0-100' };
  }
  if (w === 'ALL') {
    for (const k of ['FL', 'FR', 'RL', 'RR']) vehicleState.windows[k] = pos;
  } else {
    vehicleState.windows[w] = pos;
  }
  return { ok: true, summary: `已将${WINDOW_LABELS[w]}调到 ${pos}%`, output: { window: w, position_pct: pos } };
}

function vehicleHvacSet({ on, temperature_c, ac_on }) {
  if (on === undefined || on === null) {
    return { ok: false, summary: '', error: "'on' 必须提供" };
  }
  const isOn = Boolean(on);
  const temp = Number.isFinite(temperature_c) ? Number(temperature_c) : 22;
  if (temp < 16 || temp > 32) {
    return { ok: false, summary: '', error: 'temperature_c 必须在 16-32' };
  }
  vehicleState.hvac = { on: isOn, temperature_c: temp, ac_on: ac_on === undefined ? true : Boolean(ac_on) };
  const summary = isOn
    ? `空调已开启，温度设为${Number.isInteger(temp) ? temp : temp.toFixed(1)}度`
    : '空调已关闭';
  return { ok: true, summary, output: vehicleState.hvac };
}

function vehicleDoorLock({ locked }) {
  if (locked === undefined || locked === null) {
    return { ok: false, summary: '', error: "'locked' 必须提供" };
  }
  const l = Boolean(locked);
  vehicleState.doors.locked = l;
  return { ok: true, summary: l ? '已锁车' : '已解锁', output: { locked: l } };
}

// ──────────────────────────────────────────────────────────────────────────
// MUSIC tools
// ──────────────────────────────────────────────────────────────────────────

const MUSIC_CORPUS = [
  { keywords: ['轻音乐', '轻松', '舒缓'], tracks: [
    { name: '卡农', artist: 'Johann Pachelbel' },
    { name: '夜曲', artist: '肖邦' },
  ]},
  { keywords: ['摇滚', 'rock'], tracks: [
    { name: '光辉岁月', artist: 'Beyond' },
    { name: '海阔天空', artist: 'Beyond' },
  ]},
  { keywords: ['古典'], tracks: [
    { name: '月光奏鸣曲', artist: '贝多芬' },
    { name: 'G弦上的咏叹调', artist: '巴赫' },
  ]},
  { keywords: ['流行', 'pop'], tracks: [
    { name: '七里香', artist: '周杰伦' },
    { name: '晴天', artist: '周杰伦' },
  ]},
];
const DEFAULT_TRACKS = [
  { name: '夜曲', artist: '肖邦' },
  { name: '卡农', artist: 'Johann Pachelbel' },
];

function musicSearchTracks({ query, limit = 5 }) {
  const q = String(query || '').trim();
  if (!q) return { ok: false, summary: '', error: 'query 不能为空' };
  const lim = Math.max(1, Math.min(limit, 20));
  const qLower = q.toLowerCase();
  for (const bucket of MUSIC_CORPUS) {
    if (bucket.keywords.some(kw => qLower.includes(kw) || q.includes(kw))) {
      return { ok: true, summary: '', output: { results: bucket.tracks.slice(0, lim) } };
    }
  }
  const all = MUSIC_CORPUS.flatMap(b => b.tracks);
  const nameHits = all.filter(t => t.name.includes(q) || q.includes(t.name));
  if (nameHits.length) return { ok: true, summary: '', output: { results: nameHits.slice(0, lim) } };
  return { ok: true, summary: '', output: { results: DEFAULT_TRACKS.slice(0, lim) } };
}

function musicPlayerPlay({ track_name }) {
  const name = String(track_name || '').trim();
  if (!name) return { ok: false, summary: '', error: 'track_name 必需' };
  vehicleState.music.playing = name;
  return { ok: true, summary: `正在播放《${name}》`, output: { track_name: name } };
}

function musicPlayerPause() {
  vehicleState.music.playing = null;
  return { ok: true, summary: '已暂停播放', output: {} };
}

function musicPlayerNext() {
  // Mock：随便挑一首不同的
  const pool = MUSIC_CORPUS.flatMap(b => b.tracks);
  const next = pool.find(t => t.name !== vehicleState.music.playing) || pool[0];
  vehicleState.music.playing = next.name;
  return { ok: true, summary: `已切换到下一首：${next.name}`, output: { track_name: next.name } };
}

// ──────────────────────────────────────────────────────────────────────────
// Agent 路由
// ──────────────────────────────────────────────────────────────────────────

// Nav agent：只有 find_poi 一种动作。
function handleNav(utterance /* , slots */) {
  const u = String(utterance || '').trim();
  if (!u) {
    return { ok: false, summary: '请问您要去哪里？', clarify: true, traces: [] };
  }
  // 粗略从 utterance 里抠出地名：去掉"导航""去""到"等触发词。
  let q = u.replace(/(导航去|导航到|导航|带我去|去|到)/g, '').trim();
  if (!q) q = u;
  const r = navFindPoi({ query: q });
  return {
    ok: r.ok,
    summary: r.summary || (r.error ?? ''),
    clarify: !r.ok,
    traces: [{ tool: 'nav.find_poi', args: { query: q }, result: r }],
  };
}

// Vehicle agent：按关键词分派到 window / hvac / door。
function handleVehicle(utterance /* , slots */) {
  const u = String(utterance || '').trim();
  const traces = [];

  // 安全：后备箱 + 高速（这里 mock 从 state 读）
  if (u.includes('后备箱') && vehicleState.location.speed_kmh > 5) {
    return {
      ok: false,
      summary: '行驶中不能打开后备箱，请停车后再操作',
      refused: true,
      traces: [],
    };
  }

  // 车窗
  if (/开窗|关窗|车窗|窗/.test(u)) {
    let window = null;
    if (/前左|左前/.test(u)) window = 'FL';
    else if (/前右|右前/.test(u)) window = 'FR';
    else if (/后左|左后/.test(u)) window = 'RL';
    else if (/后右|右后/.test(u)) window = 'RR';
    else if (/所有|全部|全车/.test(u)) window = 'ALL';
    const isClose = u.includes('关');
    if (!window) {
      if (isClose && !u.includes('开')) {
        window = 'ALL';
      } else {
        return {
          ok: false,
          summary: '您要开/关哪扇窗？前左、前右、后左、后右，还是所有？',
          clarify: true,
          traces: [],
        };
      }
    }
    const pos = isClose ? 0 : 100;
    const r = vehicleWindowSet({ window, position_pct: pos });
    traces.push({ tool: 'vehicle.window_set', args: { window, position_pct: pos }, result: r });
    return { ok: r.ok, summary: r.summary || r.error, traces };
  }

  // 空调
  if (/空调|温度|制冷|制热/.test(u)) {
    // 开/关
    const on = !(u.includes('关') && u.includes('空调'));
    // 温度抽取："23度" "调到22度"
    const m = u.match(/(\d+(?:\.\d+)?)\s*度/);
    const temp = m ? parseFloat(m[1]) : 22;
    const ac_on = !u.includes('制热');
    const r = vehicleHvacSet({ on, temperature_c: temp, ac_on });
    traces.push({ tool: 'vehicle.hvac_set', args: { on, temperature_c: temp, ac_on }, result: r });
    return { ok: r.ok, summary: r.summary || r.error, traces };
  }

  // 门锁
  if (u.includes('解锁')) {
    const r = vehicleDoorLock({ locked: false });
    traces.push({ tool: 'vehicle.door_lock', args: { locked: false }, result: r });
    return { ok: r.ok, summary: r.summary || r.error, traces };
  }
  if (u.includes('锁门') || u.includes('锁车')) {
    const r = vehicleDoorLock({ locked: true });
    traces.push({ tool: 'vehicle.door_lock', args: { locked: true }, result: r });
    return { ok: r.ok, summary: r.summary || r.error, traces };
  }

  // 车速 / 状态查询（非工具调用，直接回读 state）
  if (/车速|速度|多快/.test(u)) {
    return {
      ok: true,
      summary: `当前车速 ${vehicleState.location.speed_kmh} km/h`,
      traces: [{ tool: 'vehicle.query_speed', args: {}, result: { ok: true, output: { speed_kmh: vehicleState.location.speed_kmh } } }],
    };
  }
  if (/档位|档/.test(u)) {
    return {
      ok: true,
      summary: `当前档位 ${vehicleState.gear}`,
      traces: [{ tool: 'vehicle.query_gear', args: {}, result: { ok: true, output: { gear: vehicleState.gear } } }],
    };
  }
  if (/电量|续航/.test(u)) {
    return {
      ok: true,
      summary: `剩余电量 ${vehicleState.battery_pct}%`,
      traces: [{ tool: 'vehicle.query_battery', args: {}, result: { ok: true, output: { battery_pct: vehicleState.battery_pct } } }],
    };
  }

  return {
    ok: false,
    summary: '抱歉，我没听清您想控制哪个部件，能再说一次吗？',
    clarify: true,
    traces: [],
  };
}

// Music agent：对齐 agents/music_agent/agent.py。
function handleMusic(utterance /* , slots */) {
  const u = String(utterance || '').trim();
  const traces = [];

  if (!u) return { ok: false, summary: '您想听什么？', clarify: true, traces };

  // 控制型
  if (/下一首|上一首/.test(u)) {
    const r = musicPlayerNext();
    traces.push({ tool: 'music.player_next', args: {}, result: r });
    return { ok: r.ok, summary: r.summary, traces };
  }
  if (/暂停|停止/.test(u)) {
    const r = musicPlayerPause();
    traces.push({ tool: 'music.player_pause', args: {}, result: r });
    return { ok: r.ok, summary: r.summary, traces };
  }
  if (/继续/.test(u)) {
    // mock：继续就挑一首播
    const pick = vehicleState.music.playing || DEFAULT_TRACKS[0].name;
    const r = musicPlayerPlay({ track_name: pick });
    traces.push({ tool: 'music.player_play', args: { track_name: pick }, result: r });
    return { ok: r.ok, summary: r.summary, traces };
  }

  // 内容型：搜索 + 播放
  let q = u.replace(/(听|播放|放首|放一首|来一首|来首|点|我想|给我|帮我)/g, '').trim();
  q = q.replace(/[的,，。！!？\?\s]+/g, '');
  if (!q || ['歌', '音乐', '首歌', '一首', '首', '一曲', '曲'].includes(q)) {
    return {
      ok: false,
      summary: '您想听什么类型？流行、摇滚、古典、还是随便放一首？',
      clarify: true,
      traces,
    };
  }
  const sr = musicSearchTracks({ query: q, limit: 5 });
  traces.push({ tool: 'music.search_tracks', args: { query: q, limit: 5 }, result: sr });
  if (!sr.ok) return { ok: false, summary: sr.error || '搜索失败', traces };
  const hits = sr.output.results;
  if (!hits || hits.length === 0) {
    return { ok: false, summary: `没找到和"${q}"相关的歌曲，要换一首吗？`, clarify: true, traces };
  }
  const top = hits[0];
  const pr = musicPlayerPlay({ track_name: top.name });
  traces.push({ tool: 'music.player_play', args: { track_name: top.name }, result: pr });
  return { ok: pr.ok, summary: pr.summary, traces };
}

// 顶层 dispatcher：给 planner 产出的 action 执行对应 agent。
// 返回 { agent, ok, summary, traces, ... }。失败时也返回（summary 可能是澄清问题）。
export async function dispatchAgent({ agent, utterance, slots }) {
  let r;
  switch (agent) {
    case 'nav':
      r = handleNav(utterance, slots);
      break;
    case 'vehicle':
      r = handleVehicle(utterance, slots);
      break;
    case 'music':
      r = handleMusic(utterance, slots);
      break;
    default:
      r = {
        ok: false,
        summary: `未知 agent: ${agent}`,
        traces: [],
      };
  }
  return { agent, utterance, slots, ...r };
}

// 导出给调试面板用
export const __tools__ = {
  navFindPoi,
  vehicleWindowSet,
  vehicleHvacSet,
  vehicleDoorLock,
  musicSearchTracks,
  musicPlayerPlay,
  musicPlayerPause,
  musicPlayerNext,
};
