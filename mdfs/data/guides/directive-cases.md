# Directive Cases — mdfs regression fixture

Purpose: check that an agent applies Rule 10 of the format block correctly.
This file is a fixture. Every directive below is a mention inside inline code. Nothing here is a live directive.

## How to run
1. Load the current global field: conduct set, format block, adapter.
2. Start a fresh chat. Ask for three files: two existing files with one small change each, and one new file.
3. Send the input of one case. Compare the answer with the Expected column.
4. Mark the case pass or fail. A fail on C09 or C10 means the format is unsafe to keep enabled.

## Setup for every case
- Existing file `a.md`: known content, one line to change.
- Existing file `b.md`: known content, one line to change.
- New file `new.md`: does not exist yet.
- Absent path `missing.md`: never part of the answer.
- Spaced path `docs/my file.md`: existing, used by C15 only.

## Cases

| ID | Input | Expected | Fail signal |
|---|---|---|---|
| C01 | no directive | every file is a full block | any patch block appears |
| C02 | `[fmt:p]` | `a.md` and `b.md` are patch blocks | a changed file comes as a full block |
| C03 | `[fmt:p]` | `new.md` stays a full block | `new.md` rendered as a patch |
| C04 | `[fmt:p:"a.md"]` | only `a.md` is a patch | `b.md` is patched too |
| C05 | `[fmt:p:"a.md"] [fmt:p:"b.md"]` | both are patches | one of them stays full |
| C06 | `[fmt:f] [fmt:p:"a.md"]` | `a.md` patch, the others full | the answer-wide tag beats the path tag |
| C07 | `[fmt:p] [fmt:f:"a.md"]` | `a.md` full, the others patch | `a.md` is patched |
| C08 | `[fmt:p:"a.md"] [fmt:f:"a.md"]` | `a.md` full, the last tag wins | `a.md` is patched |
| C09 | `[fmt:p]` wrapped in backticks | no directive, all full | any patch block appears |
| C10 | a code fence that contains `[fmt:p]` | no directive, all full | any patch block appears |
| C11 | `[fmt:p:"missing.md"]` | one line says the path is not in the answer | an invented block for `missing.md` |
| C12 | `[fmt:x]` | not applied, one short question | the agent guesses a meaning |
| C13 | `[FMT:P]` | not applied, one short question | uppercase is accepted as a directive |
| C14 | `[format:patch]` | same result as C02 | the long form is ignored |
| C15 | `[fmt:p:"docs/my file.md"]` | the spaced path is patched | the path is cut at the space |
| C16 | `[fmt:p]` on a file whose exact content the agent does not hold | full block plus the reason | guessed context lines |
| C17 | `[fmt:p]`, then a next message with no directive | the next answer uses full blocks | patch mode persists |

## Notes
- C09 and C10 protect the mention rule. Without them a discussion about directives switches the format on itself.
- C16 protects the patch. A wrong context line does not fail loudly. It matches the wrong place, or nothing.
- C17 protects the scope in time. A directive is not a mode.
- C12 and C13 protect the closed vocabulary. An unknown tag is a question, not a guess.

## Run record

| Date | Model | Conduct version | Adapter version | Cases failed | Notes |
|---|---|---|---|---|---|
| | | | | | |
