"""Initialize project configuration."""

from __future__ import annotations

import re
from argparse import Namespace
from pathlib import Path

from ..config import Config
from ..core.presets import install_presets, parse_preset_names, unpack_test_guides
from ..core.rules import unpack_core_rules
from .base import BaseCommand


class InitCommand(BaseCommand):
    """Command for initializing project configuration."""

    def __init__(self, args: Namespace):
        """Initialize the init command.

        Args:
            args: Parsed command-line arguments
        """
        # Init command doesn't need find_mdfs_root, override initialization
        self.args = args
        self.root = Path(getattr(args, "dir", None) or Path.cwd()).resolve()

    def execute(self) -> int:
        """Execute the init command.

        Creates the ``.mdfsrc.yaml`` config file and seeds the rules
        directory with editable copies of the packaged core rules
        (``mdfs/data`` ``1x-*`` files). The project copies replace the
        packaged core in bundles — edit them to customize the format
        rules. Also delivers the packaged test guides (``mdfs/data/guides``)
        into ``.mdfs/tests/`` — the chat-side methodology for verifying
        the core rules; they are not rule files and never enter a bundle.
        With ``--preset``, additionally copies packaged rule presets into
        the rules directory. Existing files are never overwritten.
        Directories for contexts and responses are created automatically
        when needed by bundle, paste, and other commands.

        Returns:
            Exit code (0 for success)
        """
        # Create .mdfsrc.yaml config file
        config_path = self.root / ".mdfsrc.yaml"
        if not config_path.exists():
            Config.create_default_config(config_path)
            print(f"✅ Created .mdfsrc.yaml config file in {self.root}")
        else:
            print(f"⚠️  .mdfsrc.yaml already exists in {self.root}")

        # Create the default rule file (unless configured otherwise)
        config = Config(config_path)
        self.apply_config_overrides(config)

        # Persist overrides back to .mdfsrc.yaml while preserving comments
        has_overrides = any([
            getattr(self.args, "contexts_dir", None),
            getattr(self.args, "responses_dir", None),
            getattr(self.args, "rules_dir", None),
        ])
        if has_overrides:
            config_text = config_path.read_text(encoding="utf-8")
            for key, value in [
                ("contexts_dir", getattr(self.args, "contexts_dir", None)),
                ("responses_dir", getattr(self.args, "responses_dir", None)),
                ("rules_dir", getattr(self.args, "rules_dir", None)),
            ]:
                if value is not None:
                    pattern = rf"^({key}:).*$"
                    if re.search(pattern, config_text, re.MULTILINE):
                        config_text = re.sub(
                            pattern, rf'\1 "{value}"', config_text, flags=re.MULTILINE
                        )
                    else:
                        config_text = config_text.rstrip() + f'\n{key}: "{value}"\n'
            config_path.write_text(config_text, encoding="utf-8")

        # Seed the rules directory with editable copies of the packaged
        # core rules (mdfs/data 1x-*); existing files are not overwritten.
        rules_dir = config.get_rules_dir(self.root)
        written = unpack_core_rules(rules_dir)
        if written:
            for path in written:
                print(f"✅ Created rule file: {path}")
        else:
            print(f"⚠️  Rule files already exist in {rules_dir}")

        # Deliver the packaged test guides (`mdfs/data/guides`) into
        # `.mdfs/tests/` — the chat-side methodology for verifying the
        # core rules; not rule files, so never part of the rules.
        guides_dir = self.root / ".mdfs" / "tests"
        guides = unpack_test_guides(guides_dir)
        if guides:
            for path in guides:
                print(f"✅ Created test guide: {path}")
        else:
            print(f"⚠️  Test guides already exist in {guides_dir}")

        # Deliver the requested presets (`--preset`, repeatable and
        # comma-separated) into the rules directory; same no-overwrite
        # policy. The glossary template is instantiated per project:
        # `<project>` gets the root directory name, `<PREFIX>` its
        # derived uppercase ID prefix.
        preset_names = parse_preset_names(getattr(self.args, "preset", None))
        if preset_names:
            try:
                preset_written = install_presets(preset_names, rules_dir, self.root.name)
            except ValueError as exc:
                print(f"❌ {exc}")
                return 1
            if preset_written:
                for path in preset_written:
                    print(f"✅ Created preset file: {path}")
            else:
                print(f"⚠️  Preset files already exist in {rules_dir}")
        return 0
