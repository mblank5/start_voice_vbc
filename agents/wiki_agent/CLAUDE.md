# agents/wiki-agent — scope guide

## Responsibility

Knowledge Q&A. Three-tier strategy:
1. Static facts: answer from LLM directly (no tools).
2. Dynamic facts (prices, news, today's weather): web search tool.
3. Fuzzy place queries ("附近安静点的咖啡馆"): geo search + re-rank.

Must decide tier per query; misuse of web search is a latency tax.

## Latency budget

- Tier 1 (no tool): ≤ 400 ms
- Tier 2 (1 search call): ≤ 900 ms
- Tier 3 (geo + re-rank): ≤ 1000 ms

## Tool subscriptions (initial)

See `tools_menu.py`. Candidates: `web_search`, `geo_search`, `place_rerank`.

## Forbidden

- Calling `web_search` for obviously static facts (LLM costs way less).
- Answering fuzzy places without current vehicle location (consult `VehicleState`).
