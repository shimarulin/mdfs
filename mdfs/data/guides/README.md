# Guides — verifying the mdfs rules in a live chat

This directory is delivered by `mdfs init` and holds guides, not rule
files: nothing here is bundled into contexts, and nothing here belongs
in `.mdfs/rules/`.

## What is inside

- [`directive-cases.md`](directive-cases.md) — the unit-level check: 17 cases (C01–C17) for
  the format directives. Needs a small repository with seeded files.
- [`field-acceptance-test.md`](field-acceptance-test.md) — the end-to-end check of the whole rules
  field (conduct + format + adapter) in a fresh chat with no repository:
  turns T0–T6; T1, T2 and T4 are blocking.

## How to run

1. Start a fresh chat. Load the rules field you are testing.
2. Run the scenarios in order: directive cases first, then the field
   acceptance test.
3. Paste the input fence CONTENT, not the fence itself.
4. Compare each answer with the Expected column; mark pass or fail.
5. Fill the run-record table in the file you ran.

File names carry no numeric range prefixes on purpose: the `0x-`/`1x-`/
`2x-` ranges are reserved for rule files — a guide must never match the
rule globs, even if the file is misplaced into `.mdfs/rules/`.
