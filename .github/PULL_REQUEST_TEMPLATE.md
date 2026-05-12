<!--
PR 模板 — 对齐根 CLAUDE.md §6 的要求。
填完所有节；不适用的节写 "N/A" 并简述为何。
-->

## 改了什么

<!-- 要点列表，一行一条。diff 应 <~200 行；超出请拆分。 -->

-
-

## 对应哪个 ADR / spec

<!-- 链接到 docs/adr/*.md 或 docs/specs/<module>/。
     如果引入了横切决策且还没有 ADR，先写 ADR 再来开 PR。 -->

- ADR:
- Spec:

## vibe-coded 的关键 prompt

<!-- 如果该 PR 由 Claude Code / GLM-4.5 辅助完成，粘贴或链接到
     docs/prompts_archive/ 的关键 prompt。纯手写代码写 "N/A (hand-written)"。 -->

-

## 对热路径的延迟影响

<!-- CLAUDE.md §3：改了热路径必须附 before/after 微基准。
     非热路径写 "N/A (not on hot path)"。 -->

- Before:
- After:
- Basis:

## 跑过 /review-pr 没

<!-- CLAUDE.md §6："请人类 review 之前，先运行 /review-pr。" -->

- [ ] `/review-pr` 通过
- [ ] `uv run pytest -q`（或 `PYTHONPATH=. python3.12 -m pytest -q`）通过
- [ ] `ruff check .` 无新增错误
- [ ] 改了 `contracts/`？同一 PR 内更新了所有实现
- [ ] 新增/修改 prompt？对应 eval 集通过
