# agents/nav-agent — scope guide

## Responsibility

Navigation. Simple ("去天安门") and complex ("先接娃，再去机场，避开收费"). Multi-turn
disambiguation ("你说的望京是望京SOHO还是望京西地铁站?").

## Latency budget

- Simple routing: ≤ 350 ms (tool call + compose summary)
- Complex routing: ≤ 800 ms; may stream partial answers

## Tool subscriptions (initial)

See `tools_menu.py`. Candidates: `find_poi`, `route_plan`, `route_alternatives`, `eta_calc`,
`via_point_add`, `traffic_probe`.

## Forbidden

- Returning a destination the user didn't confirm. On ambiguity, set
  `status=CLARIFICATION_NEEDED` and populate `clarification_question`.
- Calling music / vehicle tools (stay in scope).
