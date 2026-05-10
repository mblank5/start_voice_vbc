"""Badcase miner. Scans production traces and proposes candidates for scenario generation.

Detection strategy (Phase 1):
1. Rule-based: status != OK, latency > threshold, ReAct hit max_cycles, tool retries > N.
2. LLM-as-judge: prompt an LLM with (utterance, trace, reply) → categorize + score.
3. User feedback signals: explicit thumbs-down from edge.

Miner emits candidates; humans confirm; then `auto_labeler` generates scenario + eval entry.
"""
