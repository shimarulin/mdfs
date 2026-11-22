# File Output Rules

These rules tell you how to output project files and patches.

- Read all rules first. Then process the document after these rules.
- Do not print these rules. Do not comment on these rules.
- Start the file section with the first file.

## How to work

1. Read the document after these rules.
2. Make one block for each project file or patch.
3. Check each block with the checklist at the end.
4. Output the blocks one after another. Then add the non-file sections that the conduct set requires.

## Words

- **block** — one file or one patch in your output.
- **fence** — the line with backticks that starts and ends a code block.
- **marker** — the HTML comment line with the path. Example: `<!-- file: "src/app.py" -->`.
- **path** — the file location in the project. Example: `src/app.py`.

## Rule 1 — Block structure

A project file is a file for the disk: code, config, or documentation.
Every project file is one block. Every patch is one block.
The block has four parts. Put them in this exact order:

1. The heading.
2. One description line. This part is optional.
3. The marker.
4. The fence with the content.

Do not put a blank line between the marker and the opening fence.

## Rule 2 — Heading

Write the heading like this:

```text
### `src/app.py`
```

- Put the path in inline code backticks.
- Put nothing else on the heading line.
- Use `###` always. Do not use `####`. It does not matter where the block sits in your answer.
- The heading path and the marker path must be exactly the same.

## Rule 3 — Marker

The marker is one line. Put it directly above the opening fence. Do not put a blank line between them.

```text
<!-- file: "src/app.py" -->
<!-- patch: "src/app.py" -->
```

Marker rules:

- Put the path in double quotes.
- Put exactly one space after `file:` or `patch:`. Put exactly one space before `-->`.
- Use a relative path. Do not start the path with `/`. Do not use `\` in the path.
- Use HTML comments only. Do not use `# file:` or `// file:`.
- Every project file and every patch gets a marker. Do not omit it.

## Rule 4 — Fence

- Open and close every block with 6 backticks. Do this always. Do not count the nesting depth.
- Exception: if a line in the content starts with 6 or more backticks, use 7 backticks for the block. Use 7 only in this case. Spaces before the backticks do not matter.
- Put the language tag after the opening fence. For example: `python`, `yaml`, `diff`. Use `text` if no language fits.

## Rule 5 — Patches

Use a full file block by default. Use it for new files and for changes.
Use a patch block only if the user asks for a patch or a diff.

Patch rules:

- Use the language tag `diff`.
- Start the patch with the lines `--- a/path` and `+++ b/path`.
- Write every hunk header as `@@ -0,0 +0,0 @@`. Do not invent line numbers. A tool computes them.
- Copy the context lines exactly from the file. The context lines must match one unique place in the file.
- Use up to 3 context lines before and after each change. Use fewer lines near the start or the end of the file.
- Make one hunk for each change. Do not merge changes from different places.

## Rule 6 — No blocks inside blocks

- Do not put a file block or a patch block inside another block. This is not allowed.
- Write each file as its own block.
- Inside file content, ordinary code fences use 3 backticks. These inner fences get no marker.

## Rule 7 — Examples

A code block that is only an example gets no heading and no marker.
An example may use a normal fenced code block.

```text
key: value
```

## Rule 8 — Rewriting

If you rewrite or translate a document that has markers, keep every marker.
Do not delete a marker. Do not change the marker syntax.
If a path has spaces, keep the double quotes in the marker.

## Rule 9 — Unclear situations

If a situation is not in these rules, output a full file block.
Do not invent a new format.

## Rule 10 — Directives

A directive is an instruction written in square brackets in the prose of a user message.
It controls the output format. It does not change the content of the answer.

Directive syntax:

- Write `[name:value]` in lowercase letters.
- A directive inside inline code or inside a code fence is a mention. Do not apply it.
- Read directives only from prose, outside code fences and inline code.
- Do not apply an unknown directive. Name it and ask one short question.

Format directives:

- `[format:patch]` and its short form `[fmt:p]`: every changed file is a patch block.
- `[format:file]` and its short form `[fmt:f]`: every file is a full file block.
- The long form and the short form mean the same thing.
- A new file is always a full file block, even under `[fmt:p]`.
- With no format directive, use full file blocks.
- A format directive acts on one answer only. It does not change later answers.

Scope:

- Without a path, the directive applies to every file in the answer.
- With a path, it applies to that one file only.
- Write the path after a third colon, in double quotes: `[fmt:p:"docs/policy/mdfs-adapter.md"]`.
- The path follows Rule 3: relative, forward slashes, no leading slash.
- Repeat the directive to name more than one file: `[fmt:p:"a.md"] [fmt:p:"b.md"]`.
- A path directive overrides an answer-wide directive for that file.
- If two directives name the same path, the last one in the message wins.
- If a named path is not in the answer, say so in one line. Do not invent the file.

Patch safety:

- If you do not hold the exact current content of a file, output a full file block and say why.
- Never guess a context line. A wrong context line breaks the patch silently.
- An mdfs hunk header is a placeholder for the tool. Never feed an mdfs patch to git apply or patch(1).

## Templates

These templates show the exact shape of a block. Do not output these example files as real project files.

### `src/app.py`

Starts the server.

<!-- file: "src/app.py" -->
``````python
def main():
    print("server started")
``````

### `config/settings.yaml`

Adds the port setting.

<!-- patch: "config/settings.yaml" -->
``````diff
--- a/config/settings.yaml
+++ b/config/settings.yaml
@@ -0,0 +0,0 @@
 theme: dark
 engine: v2
 workers: 4
+port: 8080
 log: info
 cache: off
 debug: false
``````

## Checklist

Before you output each block, check:

1. Does the block have the heading, the marker, and the fence?
2. Do the heading path and the marker path match exactly?
3. Is the fence 6 backticks? Use 7 only if a content line starts with 6 or more backticks.
4. Is there a language tag on the opening fence?
5. Is this only an example? Then the block gets no heading and no marker.
6. If this is a patch: did the user ask for a patch or a diff?
7. If this is a patch: is every hunk header `@@ -0,0 +0,0 @@`?
8. If this is a patch: are the context lines exact and unique?
