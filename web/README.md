# Web Demo（GitHub Pages）

一个零构建、纯静态的浏览器端对话 Demo，用来**实时体验 voice-vbc 车载语音助手的效果**。

在线地址：仓库开启 Pages 后，默认为
`https://<owner>.github.io/<repo>/`（本仓库通常是
`https://mblank5.github.io/start_voice_vbc/`）。

---

## 它是什么

浏览器端跑了一套"迷你 System Agent"，对齐仓库 `agents/system_agent/` 和
`sandbox/mock_llm.py` 的架构：

```
用户输入
  │
  ▼
LongCat · planner prompt  →  JSON 计划 {thought, actions[]}
  │
  ▼
遍历 actions，串行调对应 JS mock tool（nav / vehicle / music）
  │
  ▼
所有 observation 拼起来 →  LongCat · composer prompt  →  最终回复
  │
  ▼
渲染到气泡 + 更新侧边栏车辆状态 + 调试面板
```

- LLM：走 [LongCat](https://longcat.chat) 的 OpenAI 兼容接口，模型默认
  `LongCat-Flash-Chat-2602-Exp`。
- Tools：纯 JS 写死，`web/tools/mock_tools.js`，语义跟仓库 `tools/*_tools/*_mock.py` 一致。
- Prompt：`web/prompts/planner.js`，从 `packages/prompts/templates/system_agent/planner.v1.yaml`
  的中文版本搬过来。

---

## 怎么用

1. 打开 [在线 Demo 页面](#) 或本地：
   ```bash
   python3 -m http.server 8000 -d web
   # 然后访问 http://localhost:8000
   ```
2. 在左侧"设置"面板填入 LongCat API Key（会保存到浏览器 `localStorage`，**不会**进仓库也**不会**上传后端）。
3. 直接回车发消息，或点顶部的快捷按钮：
   - "导航去天安门"
   - "关窗然后放首轻音乐"
   - "车速多少？"
   - "开空调到23度"

### 获取 LongCat API Key

到 [longcat.chat](https://longcat.chat) 登录后在控制台申请。Key 形如 `ak_xxx…`。

---

## CORS 探测结果

**✅ 直连可用。** LongCat 的 OpenAI 兼容网关返回了正确的 CORS 头：

```
access-control-allow-origin: https://<你的页面域名>
access-control-allow-methods: POST
access-control-allow-headers: authorization,content-type
access-control-allow-credentials: true
```

下面是 push 前的实测（把 `Origin` 替换成你实际的 Pages 域名）：

```bash
curl -i -X OPTIONS https://api.longcat.chat/openai/v1/chat/completions \
  -H "Origin: https://mblank5.github.io" \
  -H "Access-Control-Request-Method: POST" \
  -H "Access-Control-Request-Headers: authorization,content-type"
# HTTP/2 200
# access-control-allow-origin: https://mblank5.github.io
# access-control-allow-methods: POST
# access-control-allow-headers: authorization,content-type
```

### 如果 CORS 失败怎么办（预案）

如果某天 LongCat 网关不再回 `Access-Control-Allow-Origin`，浏览器会直接拒绝。
加一层 Cloudflare Worker 作代理即可：

```js
// Cloudflare Worker
export default {
  async fetch(req, env) {
    if (req.method === 'OPTIONS') {
      return new Response(null, {
        status: 204,
        headers: {
          'Access-Control-Allow-Origin': '*',
          'Access-Control-Allow-Methods': 'POST, OPTIONS',
          'Access-Control-Allow-Headers': 'authorization, content-type',
          'Access-Control-Max-Age': '86400',
        },
      });
    }
    const upstream = 'https://api.longcat.chat' + new URL(req.url).pathname;
    const resp = await fetch(upstream, {
      method: req.method,
      headers: req.headers,
      body: req.body,
    });
    const out = new Response(resp.body, resp);
    out.headers.set('Access-Control-Allow-Origin', '*');
    return out;
  },
};
```

部署后，把前端"Base URL"改成 Worker 的地址（保留 `/openai` 后缀）。

---

## 文件结构

```
web/
├── index.html          # 对话主界面
├── app.js              # Planner + 分派 + Composer（浏览器端顺序执行）
├── style.css           # 暗色 / 浅色 自适应
├── prompts/
│   └── planner.js      # Planner + Composer prompt 常量
└── tools/
    └── mock_tools.js   # nav / vehicle / music 的 JS mock 实现
```

---

## 已知局限

- **无多 agent 并发**：planner 能返回多个 action，但这里一次 turn 里串行执行（Python
  版在 `harness/` 里做了 asyncio 并发；浏览器 demo 一次对话体验，串行够了）。
- **无真实持久化状态**：车辆状态是内存里的 JS 对象，刷页即重置。重新打开也不会继承。
- **无记忆 agent**：不接入 `agents/memory_agent`，一次会话内最多把最近 4 轮塞进 planner。
- **mock tool 行为和 Python 版对齐但不严格等价**：POI 语料、音乐库都压缩成了一小撮，
  仅用于演示意图路由。
- **非流式**：`stream: false`，等整句返回再显示。
- **安全规则只复刻了一条**：行驶中禁止开后备箱。其它硬性拒绝场景没接。
- **planner 鲁棒性依赖 LLM**：如果 LongCat 返回不了严格 JSON（少见），会退化成澄清提问。

---

## 开发约定

- **零依赖，零构建**：不引入 npm、打包器、框架。原生 `<script type="module">` 跑 ES 模块。
- **API key 绝不入仓**：只存 `localStorage`；如果你在本地测试用过 key，记得别粘到 PR 描述里。
- **JS 代码风格**：跟仓库 Python 代码一样，写注释解释"为什么"，保持函数小而纯。
