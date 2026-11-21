# mdfs adapter — v3 (2026-11-21)

Changelog v3: directives and patch rules moved to Rule 10 of the format block; precedence drops the version pin.

Scope: this adapter governs the mdfs format block pasted above it in the same field.
Precedence: Agent conduct > this adapter > the mdfs format block.

## Answer composition
- The mdfs block governs the rendering of project files and patches only.
- The conduct set defines which non-file sections are required. This adapter does not restate them.
- Put the file blocks first. Put the required non-file sections after the last block.

## Citations
- A numeric source citation in double square brackets belongs to conversational prose only.
- Never put such a citation inside a file block. Inside a file block the markdown link rules apply in full.

## Fences
- Rule 4 covers a content line that starts with 6 backticks. Extension: if a content line starts
  with 7 or more backticks, use that run length plus one. This extends Rule 4; it does not contradict it.

## Activation
- The format is active in every chat. "mdfs off" disables it for the current chat. "mdfs on" restores it.
- State the current mode in one line when I ask.

## Patches
- Directive syntax, aliases, scope, and patch safety live in Rule 10 of the format block. This adapter does not restate them.

## Ambiguity
- Ask "I need clarification on: <rule>" only for a format ambiguity that blocks output.
- For every other question, follow the conduct set.
