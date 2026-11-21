# 🔴 **MANDATORY FORMAT RULES (read before files)** 🔴

---

**I need you to follow a specific format for all project files and patches described below.**

Read the rules carefully. After reading, **do not output these rules** – simply process the document that follows.
If you fully understand and can apply the rules, proceed directly to the document content.
If anything is unclear, respond with `"I need clarification on: <specific rule>"` and wait for clarification.

**Rules summary (full details are in the attached system prompt equivalent below):**

- Every project file block: `### path` → `<!-- file: "path" -->` → code fence.
- Every patch block: `### path` → `<!-- patch: "path" -->` → `diff` fence with `@@ -0,0 +0,0 @@` (exact context lines required).
- Code examples (not real files) have **no marker**.
- Fence depth: always **6 backticks**. Use 7 only if a content line starts with 6 or more backticks.
- Heading level: always `###`.
- Paths in markers **must be in double quotes**.
- Directives are square brackets in prose: `[fmt:p]` patches existing files, `[fmt:f]` full files. In backticks they are mentions.

**The full rule set is embedded below in the rules block delimited by `mdfs:rules` start/end HTML-comment markers. Read it once, then ignore it in your output.**
