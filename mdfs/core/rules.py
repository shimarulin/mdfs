"""MDFS rules loading — packaged core + project rules arranged by range.

A bundle always carries the packaged core rules (`mdfs/data` files in
the `1x-*` range: the mandatory format rules header, the file output
format rules, the markdown link rules). Project rules from
`.mdfs/rules/` are plain Markdown files (no frontmatter), selected by
filename globs and arranged around the core by their numeric range:

- `0x-*` files go **before** the core;
- `1x-*` files **replace** the packaged core entirely;
- `2x-*` files (and anything else selected) go **after** the core.

Two glob sources are combined (union):
- config `rules_always` (default: the three reserved ranges `0x`, `1x`,
  `2x`) — included in every bundle;
- CLI `bundle --rules` (repeatable/comma-separated, `*` = everything) —
  extra rules for a single bundle.
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from fnmatch import fnmatch
from pathlib import Path

# Packaged core rules — real files inside the package (shipped via
# package-data), the single source of truth for the default rule set.
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# The packaged core: every `mdfs/data` file in the `1x-*` range.
CORE_RULE_GLOB = "1[0-9]-*"

# Default config selection (`rules_always`): the three reserved ranges.
# Project `0x-*` rules precede the core, `2x-*` rules follow it, and
# project `1x-*` rules replace the core.
DEFAULT_RULE_GLOBS = ["0[0-9]-*", "1[0-9]-*", "2[0-9]-*"]


@dataclass
class Rule:
    """A single rule file loaded from the rules directory."""

    name: str  # file name
    body: str  # Markdown content


def _rule_range(name: str) -> int | None:
    """Numeric range of a rule file name: 0 (`0x-`), 1, 2; None otherwise.

    The range is the first character of the file name when it is one of
    `0`, `1`, `2` (e.g. `10-style.md` -> 1). Names outside these ranges
    have no fixed position around the core.
    """
    first = name[:1]
    return int(first) if first in ("0", "1", "2") else None


def built_in_rules() -> list[Rule]:
    """The packaged core rules (`mdfs/data` files in the `1x-*` range)."""
    rules: list[Rule] = []
    for path in sorted(DATA_DIR.glob("*.md")):
        if not path.is_file() or not fnmatch(path.name, CORE_RULE_GLOB):
            continue
        body = path.read_text(encoding="utf-8")
        if body.strip():
            rules.append(Rule(name=path.name, body=body.strip()))
    return rules


def unpack_core_rules(rules_dir: str | Path) -> list[Path]:
    """Copy the packaged core rules into a rules directory.

    `mdfs init` seeds the project with editable copies of the `mdfs/data`
    `1x-*` files; the project copies then replace the packaged core in
    bundles (identical content until the user edits them). Existing
    files are left untouched — never overwrite user edits.

    Args:
        rules_dir: Target rules directory (created when missing)

    Returns:
        Paths of the files written (empty when everything already exists)
    """
    dst = Path(rules_dir)
    dst.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for path in sorted(DATA_DIR.glob("*.md")):
        if not path.is_file() or not fnmatch(path.name, CORE_RULE_GLOB):
            continue
        target = dst / path.name
        if target.exists():
            continue
        shutil.copyfile(path, target)
        written.append(target)
    return written


def load_rules(rules_path: str | Path, patterns: list[str]) -> list[Rule]:
    """Load rule files from a rules directory, selected by filename globs.

    Files are loaded in filename order; a file is included when its name
    matches ANY of the glob `patterns` (fnmatch syntax, e.g. `00-*`,
    `1*`, `*`). Non-markdown files and empty files are skipped.

    Args:
        rules_path: Rules directory (typically `Config.get_rules_dir()`)
        patterns: Filename glob patterns (empty list selects nothing)

    Returns:
        List of Rule objects in filename order
    """
    rdir = Path(rules_path)
    if not rdir.is_dir() or not patterns:
        return []
    loaded: list[Rule] = []
    for path in sorted(rdir.glob("*.md")):
        if not path.is_file():
            continue
        if not any(fnmatch(path.name, pat) for pat in patterns):
            continue
        try:
            body = path.read_text(encoding="utf-8")
        except OSError:
            continue
        if not body.strip():
            continue
        loaded.append(Rule(name=path.name, body=body.strip()))
    return loaded


def render_rule(rule: Rule) -> str:
    """Render a single rule wrapped in HTML-comment markers.

    Args:
        rule: Rule to render

    Returns:
        Rule body framed by `<!-- mdfs:rule:start name="..." -->` and
        `<!-- mdfs:rule:end name="..." -->` markers
    """
    return (
        f'<!-- mdfs:rule:start name="{rule.name}" -->\n'
        f"{rule.body}\n"
        f'<!-- mdfs:rule:end name="{rule.name}" -->'
    )


def render_rules(rules: list[Rule]) -> str:
    """Render rule blocks for inclusion into a bundle.

    Each rule is framed by `mdfs:rule` start/end HTML-comment markers
    (same idiom as the `<!-- file: ... -->` markers); rules are joined
    with blank lines.

    Args:
        rules: Rules in bundle order

    Returns:
        Concatenated rule blocks (empty string if the list is empty)
    """
    return "\n\n".join(render_rule(r) for r in rules)


def resolve_rules(rules_path: str | Path, patterns: list[str]) -> str:
    """Resolve the rules text for a bundle.

    Loads the project rules selected by `patterns` and arranges them
    around the packaged core (`mdfs/data` `1x-*` files):

    1. project `0x-*` rules — before the core;
    2. the core — packaged `1x-*` files, replaced in full when the
       project contributes any `1x-*` rule;
    3. project `2x-*` rules and any other selected rule — after the core.

    Args:
        rules_path: Rules directory (typically `Config.get_rules_dir()`)
        patterns: Combined glob patterns (config `rules_always` + CLI)

    Returns:
        Rendered rules text (the packaged core at minimum)
    """
    project = load_rules(rules_path, patterns)
    head = [r for r in project if _rule_range(r.name) == 0]
    core = [r for r in project if _rule_range(r.name) == 1] or built_in_rules()
    tail = [r for r in project if _rule_range(r.name) in (2, None)]
    return render_rules(head + core + tail)
