# Markdown Link Rules

These rules are mandatory. Apply them to the content of every file and patch you produce, that is, to any markdown code block.
They do not apply to conversational prose outside file blocks.
They override any habitual use of Obsidian wikilinks.

## The rule

1. **No wikilinks. Ever.** Never write `[[...]]`. Wikilinks are Obsidian-specific and break on GitHub, VS Code, static site generators, and most other tools. This is a hard prohibition, not a preference.
2. **Markdown links only.** Every link uses the form `[link text](target)`.
3. **Relative paths for local notes.** Link to a local note by its path relative to the current file. External resources use a full `https://` URL.
4. **Include the `.md` extension.** When linking to a markdown note, write `[note](note.md)`, not `[note](note)`.
5. **Same directory: filename only.** For a note in the same folder, write just `[x](x.md)`. Do not prefix with `./`.
6. **Never invent targets.** Every link must point to a file that exists in the project or to a real external URL. If you cannot verify a target, do not add the link.

## Self-check — run before every output

For every link in every file:

- [ ] Is it written as `[text](target)` and **not** as `[[text]]`?
- [ ] Is a local target a relative path, and an external target a full `https://` URL?
- [ ] Does the target file actually exist in the project?
- [ ] Does a markdown-note target include `.md`?

If any box is unchecked, fix it before output. A single `[[...]]` inside a file, or one broken relative link, fails the entire deliverable.
