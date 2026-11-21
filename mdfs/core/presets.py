"""Preset delivery — packaged rule sets installed by `mdfs init --preset`.

A preset is a named directory under `mdfs/data/presets/` holding plain
Markdown rule files. `mdfs init --preset NAME` copies the preset's files
into the project rules directory (never overwriting, same policy as the
core rules). Before copying, two placeholders are substituted:

- `<project>` — the project root directory name (the directory that
  holds `.mdfs`);
- `<PREFIX>` — a short uppercase ID prefix derived from that name:
  initials of the words when the name has separators
  (`long-remote-tests` -> `LRT`), otherwise the first three letters
  (`mdfs` -> `MDF`).

The glossary preset (`glossary/21-agent-terms.md`) is the primary
consumer: it ships as a full template instantiated per project at
delivery time.

The packaged test guides (`mdfs/data/guides/*.md`) are **not** a preset:
`mdfs init` delivers them by default into `.mdfs/tests/` (plain copies,
no placeholders). They are the methodology for checking the core rules
in a live chat and never enter the rules — so they never enter a bundle.
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path

from .rules import DATA_DIR

# Packaged presets live next to the core rules and ship via package-data.
PRESETS_DIR = DATA_DIR / "presets"

# Placeholders substituted when a preset file is written to a project.
PROJECT_PLACEHOLDER = "<project>"
PREFIX_PLACEHOLDER = "<PREFIX>"

# Packaged test guides — chat-side scenarios for verifying the core
# rules. Delivered by `mdfs init` into `.mdfs/tests/`, never into the
# rules (they are methodology, not rule files).
TEST_GUIDES_DIR = DATA_DIR / "guides"


def available_presets() -> dict[str, list[str]]:
    """List the packaged presets.

    Returns:
        Mapping of preset name -> sorted list of its file names
    """
    presets: dict[str, list[str]] = {}
    if not PRESETS_DIR.is_dir():
        return presets
    for entry in sorted(PRESETS_DIR.iterdir()):
        if not entry.is_dir():
            continue
        names = sorted(p.name for p in entry.glob("*.md") if p.is_file())
        if names:
            presets[entry.name] = names
    return presets


def parse_preset_names(raw_values: list[str] | None) -> list[str]:
    """Parse CLI `--preset` values (repeatable and comma-separated).

    Args:
        raw_values: Raw `--preset` arguments (None when the flag is absent)

    Returns:
        List of preset names in the given order, empties dropped
    """
    names: list[str] = []
    for raw in raw_values or []:
        for part in raw.split(","):
            name = part.strip()
            if name:
                names.append(name)
    return names


def derive_id_prefix(name: str) -> str:
    """Derive a short uppercase ID prefix from the project directory name.

    When the name has separators (any run of non-letter, non-digit
    characters, underscore included) the prefix is the initials of the
    words: `long-remote-tests` -> `LRT`. A single word yields its first
    three letters: `mdfs` -> `MDF`. The result is always uppercase.

    Args:
        name: Project root directory name

    Returns:
        Uppercase prefix (empty string when the name has no word characters)
    """
    words = [w for w in re.split(r"[\W_]+", name) if w]
    if not words:
        return ""
    if len(words) == 1:
        return words[0][:3].upper()
    return "".join(w[0] for w in words).upper()


def install_presets(
    names: list[str], rules_dir: str | Path, project_name: str
) -> list[Path]:
    """Copy preset files into a project rules directory.

    Existing files are never overwritten (same policy as
    `unpack_core_rules`). `<project>` and `<PREFIX>` placeholders are
    substituted with `project_name` and its derived ID prefix.

    Args:
        names: Preset names to install (must all be packaged)
        rules_dir: Target rules directory (created when missing)
        project_name: Project root directory name for substitutions

    Returns:
        Paths of the files written (empty when everything already exists)

    Raises:
        ValueError: When any requested preset is not packaged; the message
            lists the unknown names and the available presets
    """
    presets = available_presets()
    unknown = [n for n in names if n not in presets]
    if unknown:
        available = ", ".join(sorted(presets)) or "none"
        raise ValueError(
            f"Unknown preset(s): {', '.join(unknown)}. Available presets: {available}"
        )
    prefix = derive_id_prefix(project_name)
    dst = Path(rules_dir)
    dst.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for name in names:
        for file_name in presets[name]:
            target = dst / file_name
            if target.exists():
                continue
            text = (PRESETS_DIR / name / file_name).read_text(encoding="utf-8")
            text = text.replace(PROJECT_PLACEHOLDER, project_name)
            text = text.replace(PREFIX_PLACEHOLDER, prefix)
            target.write_text(text, encoding="utf-8")
            written.append(target)
    return written


def unpack_test_guides(tests_dir: str | Path) -> list[Path]:
    """Copy the packaged test guides into `.mdfs/tests/`.

    `mdfs init` delivers `mdfs/data/guides/*.md` with every run — the
    chat-side methodology for verifying the core rules. The guides are
    written as plain copies (no placeholder substitution) and never go
    into the rules directory, so they never enter a bundle. Existing
    files are left untouched — never overwrite user edits.

    Args:
        tests_dir: Target tests directory (created when missing)

    Returns:
        Paths of the files written (empty when everything already exists)
    """
    dst = Path(tests_dir)
    dst.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for path in sorted(TEST_GUIDES_DIR.glob("*.md")):
        if not path.is_file():
            continue
        target = dst / path.name
        if target.exists():
            continue
        shutil.copyfile(path, target)
        written.append(target)
    return written
