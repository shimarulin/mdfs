# Agent Terms — TEMPLATE

This file is a template. It is not a glossary. Do not add terms to this file.

## Scope
- The glossary belongs to one project. It travels with the project files from chat to chat.
- It never goes into the global instruction field. The field holds procedures, not data.
- A new project starts with this template only. The live glossary appears with the first settled term.

## How to instantiate
1. Copy this file to .mdfs/rules/21-agent-terms.md inside the project.
2. Set the title to "# Agent Terms — <project>".
3. Choose a short ID prefix, for example OPS. Record it below. Never change it later.
4. Delete this instantiation section, the TEMPLATE notice, and the example row.
5. Keep every other section. Leave the table empty until a term is settled.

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
- ID: PREFIX-NNN. Stable. Never reused and never renumbered.
- Term: the exact spelling used in conversation.
- Definition: one line. No examples inside the cell.
- RU: the Russian rendering used in discussion.
- Origin: agent | user | standard.
- Status: proposed | shared | moved | retired.
- A moved row names the target ID. A retired row names its date and its replacement.

## Terms

ID prefix for this project: PREFIX

| ID | Term | Definition | RU | Origin | Status |
|---|---|---|---|---|---|

<!-- Example row. Delete it on instantiation.
| OPS-001 | probe | A minimal call that tests one environment claim before an assertion. | проба | agent | shared |
-->

## Growth control
- Review the table when it passes 40 rows. Retire or merge rows that no longer earn their place.
- Propose retirement of any term that has not appeared in 10 sessions.
- Keep every definition to one line. A definition that needs a paragraph is a document, not a term.

## Instantiation checklist
1. The title carries the project name.
2. The ID prefix is set and recorded.
3. The TEMPLATE notice, the instantiation section, and the example row are removed.
4. The table is empty, or every row has a confirmed definition and a status.
5. No row duplicates a term that the project termbase already holds.
