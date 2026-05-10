# agents/manual-qa-agent — scope guide

## Responsibility

Answer "how do I...", "what does this icon mean", "why is the car doing X" questions using:
- Owner's manual RAG corpus
- Live vehicle state (for diagnostic questions)

## Latency budget

- Manual-only query: ≤ 700 ms (retrieval + compose)
- State-augmented query: ≤ 800 ms

## Tool subscriptions (initial)

See `tools_menu.py`. Candidates: `manual_search`, `diagnostic_lookup`.

## Forbidden

- Answering without a citation to the manual for manual-sourced facts. Composer must be able
  to surface the citation if asked.
- Diagnosing safety-critical issues (e.g. "brake warning light") without escalation hint.
