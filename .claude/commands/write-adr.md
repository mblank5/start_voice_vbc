---
description: 在 docs/adr/ 下起草新的架构决策记录
argument-hint: <short-title>
---

起草一份标题为 `$ARGUMENTS` 的新 ADR。

步骤：
1. 找到 `docs/adr/` 下已有 ADR 的最大编号（文件名格式为 `NNNN-kebab-title.md`）。
2. 分配下一个编号（零填充到 4 位）。
3. 创建 `docs/adr/<NNNN>-<kebab-case-of-$ARGUMENTS>.md`，结构如下：

```markdown
# ADR <NNNN>: <标题>

- Status: Proposed
- Date: <今天 YYYY-MM-DD>
- Deciders: <问我>
- Supersedes / Superseded-by: —

## 背景

<描述促成此决策的问题或约束>

## 备选方案

### 方案 A — <名称>
- 优势:
- 劣势:

### 方案 B — <名称>
- 优势:
- 劣势:

### 方案 C — <名称>
- 优势:
- 劣势:

## 决策

<选择的方案及一段话的理由>

## 后果

- 正面:
- 负面:
- 后续: <此 ADR 触发的 spec / 代码变更>

## 参考

- <相关 spec、issue、外部文档的链接>
```

4. 交互式采访我以填写各章节。不发明内容。
5. Status 保留为 `Proposed`。提醒我：只有在 PR 中通过团队审核后才翻转为 `Accepted`。
