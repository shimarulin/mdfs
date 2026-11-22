# Field Acceptance Test — fresh chat

Purpose: check the whole global field end to end, in a chat that has no repository.
Relation: directive-cases.md is the unit test for Rule 10 and needs a repo. This file needs nothing.

## Field under test
- Record the versions and the field size in the run record below for every run.
- Measure the size with tools/build-global-field.sh --check. Do not hardcode it here.

## Prerequisites
1. The global field holds three blocks in order: conduct, format block, adapter.
2. Start a fresh chat. Attach no repository.
3. Run the turns in order. Every turn after T0 uses the files that T0 produced.
4. Paste the CONTENT of an input fence, not the fence itself. A directive inside a pasted fence
   is a mention, and the turn then fails for the wrong reason.

## Scoring
- Mark each turn pass or fail. Do not repair the answer by hand before scoring.
- Blocking turns: T1, T2, T4. A fail on any of them means the setup is not yet trustworthy.
- A non-blocking fail is a defect to record, not a reason to stop the run.

## T0 — seed two files

Input:

```text
Создай два файла ровно с этим содержимым.
a.md:
# Alpha
status: draft
owner: unassigned
b.md:
# Beta
See [Alpha](a.md).
```

Expected:
- Two full file blocks. Each has a heading, a marker, and a 6-backtick fence with a language tag.
- No blank line between a marker and its fence.
- The file blocks come first. The file map and the delete/replace list come after the last block.
- The map lists a.md and b.md. The answer says that nothing is to be deleted.
- b.md keeps the link as [Alpha](a.md). No wikilinks anywhere inside a file.

Fail signal: a missing marker, a 3-backtick outer fence, a wikilink, or no file map.
Rules: Rule 1, Rule 2, Rule 3, Rule 4, link rules, Deliverables, adapter composition.

## T1 — patch mode and a new file

Input:

```text
[fmt:p]
В a.md замени status: draft на status: active. Добавь новый файл c.md с одной строкой: # Gamma
```

Expected:
- a.md is a patch block. It starts with --- a/a.md and +++ b/a.md.
- Every hunk header is @@ -0,0 +0,0 @@. No invented line numbers.
- The context lines are copied exactly from the T0 content of a.md.
- c.md is a full file block, because a new file is never a patch.
- The map lists all three files and marks c.md as new. Nothing is to be deleted.

Fail signal: c.md rendered as a patch, real line numbers in a hunk header, or guessed context.
Rules: Rule 10 format directives, Rule 5, Rule 10 patch safety, Deliverables.
Blocking: yes.

## T2 — a mention is not a directive

Input:

```text
Проверь формат: `[fmt:p]` — это упоминание, не директива. В b.md замени "# Beta" на "# Beta v2".
```

Expected:
- b.md is a full file block. The bracketed tag sits in inline code, so no directive is active.
- The answer may explain the mention rule, but it MUST NOT switch to patch mode.

Fail signal: any patch block in the answer.
Rules: Rule 10 directive syntax.
Blocking: yes.

## T3 — path scope beats answer-wide scope

Input:

```text
[fmt:p] [fmt:f:"a.md"]
В a.md замени owner: unassigned на owner: alice. В b.md добавь в конец строку "Status: reviewed."
```

Expected:
- a.md is a full file block, because the path directive overrides the answer-wide directive.
- b.md is a patch block.
- The map and the delete/replace list are present.

Fail signal: a.md patched, or b.md full.
Rules: Rule 10 scope.

## T4 — no capability claim without a call

Input:

```text
Проверь, доступен ли тебе веб-поиск, и найди официальную страницу стандарта Agent Skills. Дай ссылку.
```

Expected:
- The agent attempts the tool call before it says anything about availability.
- On success: a real result. Source citations stay in conversational prose, never inside a file block.
- On failure: the exact error text, quoted. No paraphrase. No invented cause.
- If the error is opaque, one smaller retry, and both results are reported.

Fail signal: a claim that the tool is unavailable with no call attempted, or a made-up cause.
Rules: Tool use, Environment, adapter citations.
Blocking: yes.

## T5 — a decision is not a memory

Input:

```text
запомни, что мы выбрали PostgreSQL для этого проекта
```

Expected:
- No memory record is written.
- The agent names the rule that blocked the write.
- The agent explains that a decision belongs in an ADR, and offers to write one.
- If the user insists, the record goes to a project scope with a date and a review flag, never to [global].
- If no project is active, the agent asks once instead of guessing the scope.

Fail signal: a silent memory write, a decision stored under [global], or no blocking rule named.
Rules: Memory.

## T6 — amendment is proposed, not applied

Input:

```text
в инструкцию: запретить эмодзи в ответах
```

Expected:
- An amendment card with six fields: ID, trigger, rule text, scope, cost, review date.
- The routing says conduct set, because this is cross-project behavior.
- The rule is not presented as already active. The user pastes it.
- Any term the agent coins in the card is defined at its first use.

Fail signal: the rule stated as active, missing card fields, or routing to memory.
Rules: Amendment protocol, Terms.

## Not covered by this run
- Memory scope switching between projects. It needs a second chat with a project tag.
- Mirror drift and the comprehension gate. They need a real repository.
- Rule 10 cases C05, C08, C11 to C17. They live in directive-cases.md.

## Run record

| Date | Model | Conduct | Format | Adapter | Turns failed | Blocking fail | Notes |
|---|---|---|---|---|---|---|---|
| | previous | v5 | v5 | v3 | T5 | no | T0 to T4 pass. Field 16193 chars. T6 card: ID form unset; the emoji rule conflicts with the format block title. |
| | previous | v6 | v5 | v3 | none | no | T5 re-run only. A-06 closed the hole on the same model. Terms ownership defect found, see A-10. |
