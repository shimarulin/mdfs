# Agent Terms — <project>

Scope: this glossary belongs to the <project> project. It travels with the project files from
chat to chat. It never goes into the global instruction field — the field holds procedures, not
data. Normative terms of the product or the workflow live in the project termbase; this file
holds the working conversation terms.

## What belongs here
- Working terms that the user and the agent use in conversation and in agent instructions.
- Terms coined for brevity, borrowed terms, and repurposed terms.

## What does not belong here
- Normative terms of the product or the workflow. They go to the project termbase.
- Decisions and their rationale. They go to an ADR.
- Project facts and conventions. They go to AGENTS.md.
- Personal preferences. They go to memory, and only on the command "запомни".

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
- ID: <PREFIX>-NNN. Stable. Never reused and never renumbered.
- Term: the exact spelling used in conversation.
- Definition: one line. No examples inside the cell.
- RU: the Russian rendering used in discussion.
- Origin: agent | user | standard.
- Status: proposed | shared | moved | retired.
- A moved row names the target ID. A retired row names its date and its replacement.

## Terms

ID prefix for this project: <PREFIX> (derived from the project directory name at delivery)

| ID | Term | Definition | RU | Origin | Status |
|---|---|---|---|---|---|

<!-- Example rows. Delete them when the first real terms land.
| <PREFIX>-001 | probe | A minimal call that tests one environment claim before an assertion. | проба | agent | shared |
| <PREFIX>-002 | annex | Retired 2026-11-22. It meant format block and caused a misunderstanding. Use <PREFIX>-001. | — | agent | retired |
| <PREFIX>-003 | canonical source | Row moved to termbase.md as TERM-0006. The term stays active there. | канонический источник | agent | moved |
-->

## Growth control
- Review the table when it passes 40 rows. Retire or merge rows that no longer earn their place.
- Propose retirement of any term that has not appeared in 10 sessions.
- Keep every definition to one line. A definition that needs a paragraph is a document, not a term.
