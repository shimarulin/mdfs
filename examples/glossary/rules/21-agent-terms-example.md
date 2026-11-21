# Agent Terms — specs-workflow

Scope: this project only. The glossary travels with the project files from chat to chat.
It does not go into the global instruction field. New projects start from _template-agent-terms.md.
Normative workflow terms live in termbase.md. This file holds working conversation terms.

## Rules of use
- The agent defines every term it coins, borrows, or repurposes, at first use, in one line.
- The agent assumes the user's terms are known from context. It asks only when a term is unexplained,
  load-bearing, and open to two or more readings. It lists the readings and asks one short question.
- When one reading clearly dominates, the agent names it in one clause and proceeds. It never guesses silently.
- Either side may propose a term. A term is shared only after the other side confirms the definition.
- One term carries one meaning. Do not rotate synonyms for the same concept.
- Retire a term instead of redefining it. A retired row stays, with its date and its replacement.
- Move a row instead of copying it. A moved row stays as a pointer to the file that now holds the term.
- The file wins over the chat. If the file is wrong, correct the file. Do not reinterpret it silently.

## Table schema
- ID: AG-NNN. The prefix AG is fixed for this project. IDs are never reused or renumbered.
- Origin: agent | user | standard. Status: proposed | shared | moved | retired.

## Terms

| ID | Term | Definition | RU | Origin | Status |
|---|---|---|---|---|---|
| AG-001 | conduct set | The instruction block that governs agent behavior in every chat. | свод правил поведения | agent | shared |
| AG-002 | format block | The mdfs rules text that governs how files are rendered in an answer. | блок правил формата | agent | shared |
| AG-003 | adapter | A short layer between two instruction blocks. It states their precedence. | адаптер | agent | shared |
| AG-004 | annex | Retired 2026-11-21. It meant format block and caused a misunderstanding. Use AG-002. | — | agent | retired |
| AG-005 | probe | A minimal call that tests one environment claim before the agent asserts it. | проба | agent | shared |
| AG-006 | harness note | A message the wrapper appends after a tool result. It is not the tool result. | примечание обвязки | agent | shared |
| AG-007 | egress | Outbound network traffic from the sandbox to the internet. | исходящий трафик | standard | shared |
| AG-008 | canonical source | Row moved to termbase.md as TERM-0006. The term stays active there. | канонический источник | agent | moved |
| AG-009 | mirror | Row moved to termbase.md as TERM-0005. The term stays active there. | зеркало | agent | moved |
| AG-010 | drift | A mismatch between a mirror and its canonical source. | расхождение | agent | shared |
| AG-011 | layers L0 to L3 | L0 machine markers, L1 normative text, L2 informative text, L3 executable checks. | слои L0–L3 | agent | shared |
| AG-012 | PTE | Plain Technical English. An STE-inspired authoring profile. It is not ASD-certified. | простой технический английский | agent | shared |
| AG-013 | STE-lite | Retired 2026-11-21 by ADR-0001. Use PTE. | — | agent | retired |
| AG-014 | comprehension gate | Row moved to termbase.md as TERM-0008. The term stays active there. | гейт понимания | agent | moved |
| AG-015 | teach-back | The restatement of a spec in the developer's own words and language. | пересказ своими словами | standard | shared |
| AG-016 | overlay | An idempotent patch applied over vendor templates after a tool upgrade. | оверлей | agent | shared |
| AG-017 | off switch | A phrase that disables one rule for the current chat, for example "mdfs off". | выключатель правила | agent | shared |
| AG-018 | pivot language | The single language every translation passes through. English in this workflow. | опорный язык | standard | shared |
| AG-019 | directive | An instruction in square brackets in message prose that controls the output format. | директива | user | shared |
| AG-020 | mention | A directive written inside backticks or a code fence. It is text, not an instruction. | упоминание | agent | shared |

## Growth control
- Review the table when it passes 40 rows. Retire or merge rows that no longer earn their place.
- Propose retirement of any term that has not appeared in 10 sessions.
- Keep every definition to one line. A definition that needs a paragraph is a document, not a term.
