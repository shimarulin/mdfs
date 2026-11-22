# AGENTS.md — MDFS Project Architecture & Maintenance Guide

This document serves as the architectural reference and maintenance guide for the MDFS (Markdown FileSystem) project. **All code comments, documentation, and AGENTS.md itself must be maintained in English.**

## Table of Contents

1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Commands Reference](#commands-reference)
4. [Utility Functions](#utility-functions)
5. [Testing](#testing)
6. [Code Style & Conventions](#code-style--conventions)
7. [Maintenance Guidelines](#maintenance-guidelines)
8. [Key State Variables](#key-state-variables)

---

## Project Overview

**MDFS** (Markdown FileSystem) bundles project files into a single Markdown document for LLM chat, then extracts files and applies patches from the LLM response.

### Purpose
- Pack multiple project files into one Markdown document with special markers
- Enable LLMs to read and produce files correctly
- Support fuzzy patching (line numbers are hints, context lines matter)
- Provide chronological history of contexts and responses
- Zero dependencies (Python 3.10+ stdlib only)

### Key Features
- Bundle any number of project files into `.md`
- Extract files from LLM responses back to disk
- Fuzzy patch application for LLM-generated diffs
- Clipboard integration
- Shell completions (zsh, bash, fish)
- Chronological history with timestamps

---

## Architecture

### Directory Structure

```
mdfs/
├── __main__.py              # CLI entry point, argument parser
├── __init__.py              # Package initialization
├── config.py                # Configuration management (NEW)
├── data/                    # Packaged core rules (the `1x-*` range)
│   ├── 10-mandatory-format-rules-header.md   # mandatory format rules header
│   ├── 11-file-output-format.md              # file/patch output format rules
│   ├── 12-markdown-links-rules.md            # markdown link rules
│   ├── presets/             # Packaged rule presets (`mdfs init --preset`)
│   │   ├── qwen/            #   agent conduct + mdfs adapter
│   │   └── glossary/        #   project glossary template (instantiated per project)
│   └── guides/               # Packaged test guides — delivered by every `mdfs init`
├── completions/             # Packaged shell completion scripts (used by setup)
│   ├── bash/mdfs            # Bash completion script
│   ├── zsh/_mdfs            # Zsh completion script
│   └── fish/mdfs.fish       # Fish completion script
├── shell_setup.py           # Shell detection and config block management
├── utils.py                 # Utility functions (clipboard, validation, etc.)
├── commands/                # Command implementations
│   ├── __init__.py
│   ├── base.py             # BaseCommand abstract base class
│   ├── init.py             # Initialize .mdfs directory
│   ├── bundle.py           # Bundle files into context
│   ├── paste.py            # Save and extract from clipboard
│   ├── extract.py          # Extract files from Markdown
│   ├── log.py              # Show history of contexts/responses
│   └── setup.py            # Shell setup and completions
└── core/                   # Core functionality modules
    ├── __init__.py
    ├── bundler.py          # File bundling logic
    ├── rules.py            # Rules loading (.mdfs/rules/, filename globs)
    ├── extractor.py        # File extraction and patching logic
    ├── parser.py           # Markdown marker parsing
    ├── patcher.py          # Patch application logic
    ├── presets.py          # Preset delivery (`mdfs init --preset`)
    └── gitignore.py        # .gitignore handling

tests/                      # Test suite
├── test_*.py              # Unit and integration tests
└── (uses pytest)
```

### Component Relationships

```
__main__.py (CLI parser)
    ↓
commands/*Command classes
    ↓
core/* (business logic)
    ↓
utils.py (helpers)
```

### Data Flow

1. **Bundle Flow**: User files → bundler → context.md
2. **Extract Flow**: response.md → parser → extractor → files + patches
3. **Clipboard Flow**: paste (get) → utils.get_clipboard() → extract
4. **Output Flow**: copy_to_clipboard → utils.copy_to_clipboard() → system clipboard

---

## Commands Reference

Each command is implemented as a class in `mdfs/commands/` and registered in `__main__.py`.

### Command Pattern

All command classes follow this pattern:

```python
class CommandNameCommand:
    def __init__(self, args: Namespace):
        self.args = args
    
    def execute(self) -> int:
        """Execute command. Return 0 on success, non-zero on error."""
        # implementation
        return 0
```

### Available Commands

#### `mdfs init` — Initialize Project Configuration

**Class**: `InitCommand` (`mdfs/commands/init.py`)

**Purpose**: Create `.mdfsrc.yaml` configuration file and the rules directory

**Parameters**:
- `-d, --dir` (optional, global flag): Project directory (default: current) — accepted before and after the subcommand (`mdfs -d X init` and `mdfs init -d X`)
- `--contexts-dir` (optional, global flag): Override contexts directory (saved to `.mdfsrc.yaml`)
- `--responses-dir` (optional, global flag): Override responses directory (saved to `.mdfsrc.yaml`)
- `--rules-dir` (optional, global flag): Override rules directory (saved to `.mdfsrc.yaml`)
- `--preset NAME` (optional, repeatable/comma-separated): Deliver packaged rule presets into the rules directory

**Creates**:
```
.mdfsrc.yaml                      # Project configuration file
.mdfs/rules/1x-*.md               # Editable copies of the packaged core rules
.mdfs/guides/*.md                  # Test guides (delivered by every run)
.mdfs/rules/<preset files>        # With --preset: preset files (see Packaged presets)
```

**Notes**:
- Creates `.mdfsrc.yaml` configuration file
- Seeds the rules directory with editable copies of the packaged core rules (`mdfs/data` `1x-*` files) — edit them to customize the format rules; the project copies replace the packaged core in bundles
- Delivers the packaged test guides (`mdfs/data/guides`) into `.mdfs/guides/` with every run — the chat-side methodology for verifying the core rules; not rule files, so never part of the rules and never bundled
- With `--preset`, copies the preset's files into the rules directory (`mdfs/data/presets/<name>/`), substituting `<project>` (root directory name) and `<PREFIX>` (derived uppercase ID prefix) placeholders — see [Packaged presets](#packaged-presets); unknown preset names fail with exit code `1`
- Existing rule files are **never overwritten** (safe to re-run)
- Project rules (`0x-*` / `2x-*`) can be placed into the rules directory
- Directory override flags (`--contexts-dir`, `--responses-dir`, `--rules-dir`) are persisted back to `.mdfsrc.yaml` while preserving existing comments and structure
- Other directories are created automatically by `bundle`, `paste`, and other commands as needed
- Users can customize directory paths in `.mdfsrc.yaml` before using other commands
- Safe to run multiple times (idempotent)

---

#### `mdfs bundle` — Pack Rules and Files for LLM

**Class**: `BundleCommand` (`mdfs/commands/bundle.py`)

**Purpose**: Pack `.mdfs/rules/` and project files into a single Markdown document

**Parameters**:
- `files` (positional, optional): File paths or directories to include. **Without files, bundles only the rules** (rules-only mode for session start)
- `-l, --label` (optional): Human-readable label for filename
- `-o, --output` (optional): Custom output path
- `-q, --query` (optional): User question appended to the bundle
- `--clip` (flag): Also copy the bundle to clipboard
- `--rules GLOB` (repeatable/comma-separated): Extra rules to include, by filename globs (`*` = all; on top of config `rules_always`)
- `--no-preamble` (flag): Emit no rules text at all — only the file sections and the question (no rules block, no TOC, no per-file reminders)
- `--no-gitignore` (flag): Include .gitignore'd files

**Output**: `.mdfs/contexts/<timestamp>__<label>.md`

**Process**:
1. Resolves rules: the packaged core (`mdfs/data` `1x-*` files) plus project rules from `.mdfs/rules/` (filename order) selected by globs — config `rules_always` (default `0[0-9]-*`, `1[0-9]-*`, `2[0-9]-*`) + `--rules` globs; project `0x-*` rules go before the core, `2x-*` (and anything else selected) after it, project `1x-*` rules replace the core
2. With files: inserts the rules inside the `<!-- mdfs:rules:start -->` / `<!-- mdfs:rules:end -->` block (each rule framed by `mdfs:rule` start/end markers) at the top of the document, adds a transition line and table of contents, marks each file with `<!-- file: path -->` markers
3. Without files: produces a rules-only document (rules block + persistence footer, no TOC, no file sections); with `--no-preamble` neither the rules block nor the footer is emitted
4. With `-q/--query`: appends a `<!-- question -->` / `## Question` section at the end (not a parseable marker)
5. With `--clip`: copies the document to the system clipboard
6. Saves to contexts directory with timestamp

---

#### `mdfs paste` — Save Clipboard Response

**Class**: `PasteCommand` (`mdfs/commands/paste.py`)

**Purpose**: Save clipboard content as response file, optionally extract

**Parameters**:
- `label` (positional, optional): Label for filename
- `-x, --extract` (flag): Also extract files and apply patches
- `--dry-run` (flag): Show what would happen without writing

**Output**: `.mdfs/responses/<timestamp>__<label>.md`

**Process**:
1. Reads from system clipboard (empty clipboard: prints an error and returns exit code `1`)
2. Saves to responses directory with timestamp (with `--dry-run`: only reports what would be written, saves nothing)
3. Reports the detected block counts (`N file(s), M patch(es) detected`); when both are zero, prints a neutral warning (`⚠️ No mdfs markers found — content saved as-is`) and still saves — plain prose answers without extractable blocks are legitimate
4. If `--extract`: invokes extraction and patching

---

#### `mdfs extract` — Extract Files from Markdown

**Class**: `ExtractCommand` (`mdfs/commands/extract.py`)

**Purpose**: Extract files and apply patches from Markdown

**Parameters**:
- `input` (positional, required): Path to Markdown file
- `--dry-run` (flag): Preview without writing
- `-f, --force` (flag): Force overwrite without prompting

**Process**:
1. Parses markers: `<!-- file: ... -->` and `<!-- patch: ... -->`
2. For files: writes to disk (prompts if exists unless `-f`)
3. For patches: applies unified diffs with fuzzy matching
4. Fuzzy matching: line numbers are hints, context lines matter

---

#### `mdfs log` — Show History

**Class**: `LogCommand` (`mdfs/commands/log.py`)

**Purpose**: Display chronological history of contexts and responses

**Parameters**:
- `-d, --dir` (optional, global flag): Project directory (default: current) — accepted before and after the subcommand

**Output**: Timestamped list of bundles and responses

---

#### `mdfs setup` — Shell Configuration

**Class**: `SetupCommand` (`mdfs/commands/setup.py`)

**Purpose**: Install/uninstall shell completions and PATH configuration

**Parameters**:
- `-i, --install-completions` (flag): Install for current shell
- `-u, --uninstall-completions` (flag): Uninstall for current shell
- (none): Interactive mode (auto-detect and ask)

**Supports**: zsh, bash, fish

**Process**:
1. Detects current shell
2. Modifies shell config files (.zshenv, .bashrc, etc.)
3. Adds PATH and completions configuration
4. Creates backups before modifying
5. Fully idempotent

---

## Configuration System

### Overview

MDFS supports configuration via `.mdfsrc.yaml` file, allowing users to:
- Customize `contexts_dir` and `responses_dir` paths
- Work with non-standard project structures

Bundled rules come from the packaged core (`mdfs/data` `1x-*` files)
plus the project's `.mdfs/rules/` directory
(see [Rules Directory](#rules-directory-mdfsrules)). The directory paths
and the selected globs (`rules_always`) are configurable via
`.mdfsrc.yaml`.

The configuration file is searched starting from the current working directory upward to the filesystem root.

### `.mdfsrc.yaml` Format

```yaml
# Directory for bundled context files (default: .mdfs/contexts)
contexts_dir: ".mdfs/contexts"

# Directory for LLM response files (default: .mdfs/responses)
responses_dir: ".mdfs/responses"

# Directory with rule files (default: .mdfs/rules)
rules_dir: ".mdfs/rules"

# Rules included in every bundle (filename globs).
# Default: the three reserved ranges — project 0x-* rules go before the
# packaged core, 2x-* rules after it; project 1x-* rules replace the core.
rules_always:
  - "0[0-9]-*"
  - "1[0-9]-*"
  - "2[0-9]-*"
```

### Rules Directory (`.mdfs/rules/`)

**Location**: `mdfs/core/rules.py`

Rules are plain Markdown files loaded from `.mdfs/rules/` and arranged
around the **packaged core** — the `mdfs/data` files in the `1x-*` range,
included in every bundle:
- `10-mandatory-format-rules-header.md` — mandatory format rules header
- `11-file-output-format.md` — file/patch output format rules
- `12-markdown-links-rules.md` — markdown link rules

There is **no frontmatter**: the entire file is the rule body.

**Selection**: filename globs, combined from two sources (union):
- config `rules_always` (default `0[0-9]-*`, `1[0-9]-*`, `2[0-9]-*` —
  the three reserved ranges)
- CLI `bundle --rules` (repeatable/comma-separated, `*` = all)

**Arrangement** (by the numeric range of the file name):
- project `0x-*` files go **before** the core;
- project `1x-*` files **replace** the packaged core entirely;
- project `2x-*` files (and anything else selected) go **after** the core.

**Ordering**: within each group — filename order (numeric prefixes pin
the sequence). No token budget, truncation or dropping — every included
file is written to the bundle in full.

**Key functions**:
- `built_in_rules() -> list[Rule]` — packaged core (`mdfs/data` `1x-*` files)
- `unpack_core_rules(rules_dir) -> list[Path]` — copy the core into a rules directory (never overwrites; used by `mdfs init`)
- `load_rules(rules_path, patterns) -> list[Rule]` — load rules selected by filename globs
- `render_rule(rule) -> str` — one rule framed by `mdfs:rule` start/end markers
- `render_rules(rules) -> str` — rule blocks joined with blank lines
- `resolve_rules(rules_path, patterns) -> str` — load project rules + arrange around the packaged core
- `parse_rule_globs(raw_values) -> list[str]` — CLI `--rules` parser (bundle.py)

**Used by**: `BundleCommand` (passes `resolve_rules()` output to `bundle()`); `InitCommand` seeds the rules directory with editable copies of the core (`unpack_core_rules()`)

### Usage

1. Create `.mdfsrc.yaml` in project root (or run `mdfs init`)
2. Customize paths and `rules_always` globs as needed
3. Place rule files in `.mdfs/rules/` (plain Markdown, no frontmatter)
4. Rules are automatically included in every `mdfs bundle` invocation per the globs

### Configuration Class

**Location**: `mdfs/config.py`

**Key Methods**:
- `Config()` — Load config from `.mdfsrc.yaml`
- `get_contexts_dir(base_dir)` — Get contexts directory path
- `get_responses_dir(base_dir)` — Get responses directory path
- `get_rules_dir(base_dir)` — Get rules directory path (default `.mdfs/rules`)
- `get_rules_always()` — Get `rules_always` glob patterns (default: the three reserved ranges `0[0-9]-*`, `1[0-9]-*`, `2[0-9]-*`)
- `is_configured()` — Check if config file exists
- `create_default_config(path)` — Create default `.mdfsrc.yaml`
- `override(contexts_dir, responses_dir, rules_dir, rules_always)` — Override config with command-line arguments (takes precedence over `.mdfsrc.yaml`)

### Command-line Config Overrides

All commands except `setup` support global flags to override configuration values (take precedence over `.mdfsrc.yaml`):

- `-d, --dir PATH` — Project directory (default: current)
- `--contexts-dir PATH` — Override contexts directory
- `--responses-dir PATH` — Override responses directory
- `--rules-dir PATH` — Override rules directory

All four are accepted both before and after the subcommand (`mdfs -d X log`
and `mdfs log -d X` both work) via a shared argparse parent parser.

**Example usage:**
```bash
mdfs bundle src/ --contexts-dir ./my-contexts
mdfs paste label --responses-dir ./my-responses -x
mdfs log --contexts-dir ./my-contexts
mdfs log -d /path/to/project
```

Overrides are applied in `BaseCommand.apply_config_overrides()` method, which is called by commands after loading configuration.

---

## Utility Functions

All utilities are in `mdfs/utils.py`. Public functions:

### `get_clipboard() -> str`
Read system clipboard content.
- **macOS**: Uses `pbpaste`
- **Linux**: Tries `wl-paste`, `xclip`, `xsel` (in order)
- **Raises**: `SystemExit(1)` if clipboard unavailable

### `copy_to_clipboard(text: str) -> None`
Write text to system clipboard.
- **macOS**: Uses `pbcopy`
- **Linux**: Tries `wl-copy`, `xclip`, `xsel` (in order)
- **Raises**: `SystemExit(1)` if clipboard unavailable

### Other Utilities
See `mdfs/utils.py` source for additional helper functions (validation, path handling, etc.)

---

## Core Modules

### `mdfs/core/bundler.py` — File Bundling

Responsible for:
- Reading project files
- Formatting with MDFS markers
- Building context documents with the rules block (packaged core + project rules)
- Rules-only mode (no files) and trailing Question section (`-q/--query`)

**Key functions**:
- `bundle()` — Main bundling logic (`include_preamble=False` emits no rules text at all)
- `QUICK_REMINDER_TEXT` — reminder emitted before each file (preamble wrapper only)
- `RULES_ONLY_FOOTER` — persistence note appended in rules-only mode

### `mdfs/core/extractor.py` — File Extraction & Patching

Responsible for:
- Parsing markers from Markdown
- Extracting file content
- Applying unified diff patches
- Fuzzy matching for patch application

**Key Classes**:
- `Extractor` — Extraction and patching logic
- `FileExtraction` — Result of parsing a file block
- `PatchExtraction` — Result of parsing a patch block

### `mdfs/core/parser.py` — Marker Parsing

Responsible for:
- Finding MDFS markers in Markdown
- Validating marker syntax
- Extracting paths and content

**Marker Formats**:
```markdown
<!-- file: "path/to/file.ext" -->
```lang
content
```

<!-- patch: "path/to/file.ext" -->
```diff
--- a/path/to/file.ext
+++ b/path/to/file.ext
@@ context @@
content
```
```

### `mdfs/core/gitignore.py` — .gitignore Handling

Responsible for:
- Parsing `.gitignore` files
- Determining if a path should be ignored
- Building file lists for bundling

### `mdfs/core/rules.py` — Rules Loading

Responsible for:
- Loading `.mdfs/rules/*.md` files (plain Markdown, no frontmatter)
- Selection: filename globs (config `rules_always` + CLI `--rules`)
- Arrangement around the packaged core: project `0x-*` before it,
  `2x-*` (and anything else selected) after it, project `1x-*` replaces it
- Loading the packaged core: `mdfs/data` `1x-*` files

---

### `mdfs/core/presets.py` — Preset Delivery

Responsible for:
- Discovering packaged presets (`mdfs/data/presets/<name>/*.md`)
- Copying preset files into a project rules directory (never overwrites)
- Substituting `<project>` (project root directory name) and `<PREFIX>`
  (derived uppercase ID prefix) placeholders at delivery time
- Parsing CLI `--preset` values (repeatable/comma-separated)
- Delivering the packaged test guides (`mdfs/data/guides/*.md`) into
  `.mdfs/guides/` — plain copies, never into the rules

**Key functions**:
- `available_presets() -> dict[str, list[str]]` — packaged presets: name -> file names
- `parse_preset_names(raw_values) -> list[str]` — CLI `--preset` parser
- `derive_id_prefix(name) -> str` — uppercase ID prefix from a directory name (word initials when the name has separators, e.g. `long-remote-tests` -> `LRT`; first three letters for a single word, e.g. `mdfs` -> `MDF`)
- `install_presets(names, rules_dir, project_name) -> list[Path]` — copy preset files with placeholder substitution; raises `ValueError` on unknown names
- `unpack_guides(guides_dir) -> list[Path]` — copy the packaged test guides into `.mdfs/guides/` (never overwrites)

**Used by**: `InitCommand` (`--preset` flag and default guide delivery)

---

## Testing

### Running Tests

```bash
# All tests
uv run --extra test pytest

# Specific test file
uv run --extra test pytest tests/test_bundler.py

# Verbose with coverage
uv run --extra test pytest --cov=mdfs --cov-report=term-missing
```

### Test Organization

```
tests/
├── test_init_and_log.py        # init, log commands
├── test_bundler.py             # bundling logic
├── test_rules.py               # rules loading (.mdfs/rules/) [NEW]
├── test_presets.py             # preset delivery (mdfs init --preset) [NEW]
├── test_extractor.py           # extraction and patching
├── test_parser.py              # marker parsing
├── test_cli_integration.py      # end-to-end CLI tests
├── test_setup_command.py        # shell setup command
└── test_naming.py              # timestamp and naming
```

### Test Coverage Goals
- Unit tests for core modules
- Integration tests for command workflows
- CLI tests for argument parsing and execution

### Writing Tests
1. Use `pytest` framework
2. Follow naming: `test_<feature>.py`
3. Group related tests in classes: `class Test<Feature>:`
4. Use descriptive test names: `def test_<specific_behavior>():`
5. Mock external dependencies (filesystem, clipboard, shell commands)

---

## Code Style & Conventions

### Naming Conventions

#### Filename Format for Contexts and Responses

All bundled context files and response files follow this format:

```
YYYY-MM-DD_HHMMSS__Readable_label.md
```

**Examples**:
- `2026-04-09_204748__Система_заметок.md` (Russian)
- `2026-04-09_143022__Настройка_WireGuard.md` (Russian)
- `2026-04-10_091500__Initial_setup.md` (English)

**Rules**:
- **Timestamp**: `YYYY-MM-DD_HHMMSS` format (no colons for Windows/Android compatibility)
- **Separator**: Double underscore `__` between timestamp and label
- **Label**: Human-readable name for the file
  - First letter is capitalized (e.g., `Initial_setup`, not `initial_setup`)
  - Remaining letters are lowercase
  - Spaces replaced with underscores
  - Special characters removed
  - Language: Use original language (Russian, English, etc.)
- **Extension**: Always `.md`

**Empty Labels**: If no label is provided or label contains only special characters, filename is timestamp only: `YYYY-MM-DD_HHMMSS.md`

**Implementation**: `mdfs/utils.py` provides:
- `timestamp()` — Generate timestamp in `YYYY-MM-DD_HHMMSS` format
- `sanitize_label(label)` — Sanitize label with capitalization rules
- `make_filename(label)` — Generate complete filename with timestamp and optional label

### Python Style
- **Format**: Follow PEP 8
- **Type hints**: Use for function signatures
- **Imports**: Organize as stdlib, then third-party, then local
- **Comments**: English only, clear and concise

### Documentation
- All code comments **must be in English**
- Docstrings for all public classes and functions
- Use Google-style docstring format

### File Organization
- One command class per file in `mdfs/commands/`
- Related utilities grouped in `mdfs/core/`
- Tests mirror source structure

### Naming Conventions
- **Commands**: `NameCommand` class in `name.py`
- **Functions**: `snake_case`
- **Constants**: `CONSTANT_CASE`
- **Private**: Prefix with `_`

---

## Maintenance Guidelines

### When to Update AGENTS.md

AGENTS.md **must be updated** whenever any of the following occur:

#### 1. Command Changes
- **Adding** a new command: Add section to Commands Reference
- **Modifying** a command: Update parameters and behavior description
- **Removing** a command: Remove from Commands Reference and __main__.py

**Also update**:
- `mdfs/completions/bash/mdfs` — Add command and its flags
- `mdfs/completions/zsh/_mdfs` — Add command and its flags with descriptions
- `mdfs/completions/fish/mdfs.fish` — Add command and its flags with descriptions
- `README.md` — Document command for users

#### 2. Function & Configuration Changes
- **Adding** a public function in utils.py or core modules: Add to Utility Functions
- **Modifying** function signature: Update parameters and behavior
- **Removing** a function: Remove from Utility Functions section
- **Adding** configuration options: Update Configuration System section in AGENTS.md and README.md
- **Adding** global command-line flags: Update all commands in `mdfs/completions/bash/mdfs`, `mdfs/completions/zsh/_mdfs`, and `mdfs/completions/fish/mdfs.fish`

#### 3. Architecture Changes
- **Adding** new module: Update Architecture section
- **Moving** code between files: Update directory structure
- **Changing** data flow: Update Component Relationships

#### 4. All Changes Require
- ✅ Code comments in English
- ✅ Update AGENTS.md accordingly
- ✅ Add/update tests
- ✅ Update README if user-facing
- ✅ Update shell completions if command added/modified:
  - `mdfs/completions/bash/mdfs` — Bash completion script
  - `mdfs/completions/zsh/_mdfs` — Zsh completion script
  - `mdfs/completions/fish/mdfs.fish` — Fish completion script

### Maintenance Checklist

Before committing changes:

- [ ] Code written in English with English comments
- [ ] AGENTS.md updated for any architectural/command/function changes
- [ ] Tests added or updated
- [ ] README updated if user-facing changes
- [ ] Shell completions updated if command added/modified
- [ ] All tests pass: `uv run --with pytest pytest`
- [ ] Code follows style guidelines

### Common Scenarios

**Adding a new command**:
1. Create `mdfs/commands/newcommand.py` with `NewcommandCommand` class
2. Register in `mdfs/__main__.py` (add to parser and commands dict)
3. Update `mdfs/commands/__init__.py` to export class
4. Add to AGENTS.md Commands Reference section
5. Add command and flags to `mdfs/completions/bash/mdfs`
6. Add command and flags to `mdfs/completions/zsh/_mdfs` and `mdfs/completions/fish/mdfs.fish` with descriptions
7. Update README.md with command documentation
8. Add tests in `tests/test_newcommand.py`

**Modifying existing command**:
1. Edit `mdfs/commands/commandname.py`
2. Update AGENTS.md Commands Reference section
3. Update `mdfs/completions/bash/mdfs` if parameters changed (add new flags)
4. Update `mdfs/completions/zsh/_mdfs` and `mdfs/completions/fish/mdfs.fish` if parameters changed (add new flags with descriptions)
5. Update README.md if user-facing changes
6. Update/add tests in `tests/test_<command>.py`

**Adding global flags** (e.g., `--contexts-dir`):
1. Add flag definition in `mdfs/__main__.py` parser
2. Document in AGENTS.md Configuration System section
3. Add to all relevant command classes in `mdfs/commands/`
4. Update all commands in `mdfs/completions/bash/mdfs` to include new global flags
5. Update all commands in `mdfs/completions/zsh/_mdfs` and `mdfs/completions/fish/mdfs.fish` to include new global flags with descriptions
6. Document in README.md Configuration section
7. Add tests for new override functionality

**Adding utility function**:
1. Add to `mdfs/utils.py`
2. Add to AGENTS.md Utility Functions section
3. Add tests for new function
4. Document with docstring (English)

---

## Key State Variables

### .mdfs Directory Structure

```
.mdfs/
├── .gitignore              # Prevents contexts/ and responses/ from being tracked
├── rules/                  # Project rules (plain .md files; 0x-*/2x-* extend the packaged core, 1x-* replaces it)
├── guides/                 # Test guides delivered by mdfs init (methodology, not rules; tracked in git)
├── contexts/               # Generated context files (gitignored)
│   └── <timestamp>__<label>.md
└── responses/              # Generated response files (gitignored)
    └── <timestamp>__<label>.md
```

### Packaged core rules

**Location**: `mdfs/data/*.md` — real files inside the package, the
**single source of truth** (no duplicate constants in Python)

**Files** (the `1x-*` range — included in every bundle):
- `10-mandatory-format-rules-header.md` — mandatory format rules header
- `11-file-output-format.md` — file/patch output format rules
- `12-markdown-links-rules.md` — markdown link rules

**Used by**:
- `mdfs/core/rules.py` — `built_in_rules()` loads them: the default core
  of every bundle, replaced in full when the project rules directory
  contains any `1x-*` file
- `mdfs init` — writes editable copies into the project rules directory (existing files are never overwritten)

**Format**: Markdown with sections on markers, fence depth, patching, etc.

**Note**: `QUICK_REMINDER_TEXT` lives in `mdfs/core/bundler.py` (the only consumer)

### Packaged presets

**Location**: `mdfs/data/presets/<name>/*.md` — real files inside the
package (shipped via package-data), delivered by
`mdfs init --preset NAME` into the project rules directory (never
overwrites; repeatable and comma-separated flag).

**Presets**:
- `qwen` — `00-agent-conduct.md` (agent conduct conventions, `0x-*`
  range), `20-mdfs-adapter.md` (mdfs adapter, `2x-*` range)
- `glossary` — `21-agent-terms.md`: full glossary template, instantiated
  per project at delivery (`<project>` → root directory name, `<PREFIX>`
  → derived uppercase ID prefix)

**Test guides** (not a preset): `mdfs/data/guides/README.md` (index),
`directive-cases.md`, `field-acceptance-test.md` — the chat-side
methodology for verifying the core rules in a live chat. Delivered by
every `mdfs init` into `.mdfs/guides/` (plain copies, never
overwritten); not rule files, so never part of the rules and never
bundled. Guide file names carry no numeric range prefixes on purpose:
`0x-`/`1x-`/`2x-` are reserved for rules, so a guide never matches the
rule globs even if misplaced into `.mdfs/rules/`. See `unpack_guides()`.

**Placeholders** (substituted in any preset file at delivery):
- `<project>` — the project root directory name (the directory holding `.mdfs`)
- `<PREFIX>` — `mdfs/core/presets.py` `derive_id_prefix()`: word initials
  when the name has separators, else the first three letters; always uppercase

**Used by**: `mdfs/commands/init.py` (InitCommand `--preset`),
`mdfs/core/presets.py` (`available_presets()`, `install_presets()`)

### File Formats

#### MDFS Markers

```markdown
<!-- file: "path/to/file.ext" -->
<!-- patch: "path/to/file.ext" -->
```

#### Headings

```markdown
### `path/to/file.ext`   (or #### for nested)
```

#### Language Tags

```markdown
```python
```bash
```diff
```

### Timestamps

Format: `YYYY-MM-DD_HHMMSS`

Used in:
- Context filenames: `.mdfs/contexts/<timestamp>__<label>.md`
- Response filenames: `.mdfs/responses/<timestamp>__<label>.md`

---

## References

- **README.md** — User-facing documentation
- **SETUP_SCRIPT_GUIDE.md** — Shell setup details
- **.gitignore** — Files excluded from bundle by default
- **pyproject.toml** — Python project configuration

---

**Last Updated**: 2026-11-22

**Document Status**: Living document. Update whenever making changes to commands, functions, or architecture.
