"""Tests for preset delivery (`mdfs init --preset`)."""

import argparse
import tempfile
import unittest
from pathlib import Path

from mdfs.commands import InitCommand
from mdfs.core.presets import (
    available_presets,
    derive_id_prefix,
    install_presets,
    parse_preset_names,
    unpack_guides,
)


class TestDeriveIdPrefix(unittest.TestCase):

    def test_multi_word_hyphenated(self):
        """Initials of hyphen-separated words, uppercase."""
        self.assertEqual(derive_id_prefix("long-remote-tests"), "LRT")

    def test_multi_word_underscored(self):
        """Underscore counts as a separator too."""
        self.assertEqual(derive_id_prefix("long_remote_tests"), "LRT")

    def test_single_word(self):
        """A single word yields its first three letters."""
        self.assertEqual(derive_id_prefix("mdfs"), "MDF")

    def test_single_word_shorter_than_three(self):
        """A short single word yields itself, uppercased."""
        self.assertEqual(derive_id_prefix("go"), "GO")

    def test_always_uppercase(self):
        """Lowercase input still produces an uppercase prefix."""
        self.assertEqual(derive_id_prefix("my-project"), "MP")

    def test_cyrillic_single_word(self):
        """Non-ASCII letters are first-class word characters."""
        self.assertEqual(derive_id_prefix("заметки"), "ЗАМ")

    def test_no_word_characters(self):
        """A name without word characters yields an empty prefix."""
        self.assertEqual(derive_id_prefix("---"), "")


class TestParsePresetNames(unittest.TestCase):

    def test_none(self):
        """Absent flag selects nothing."""
        self.assertEqual(parse_preset_names(None), [])

    def test_comma_separated(self):
        """Comma-separated values are split."""
        self.assertEqual(parse_preset_names(["qwen,glossary"]), ["qwen", "glossary"])

    def test_repeated_and_combined(self):
        """Repeated flags and commas combine in order."""
        self.assertEqual(
            parse_preset_names(["qwen", "glossary,tests"]), ["qwen", "glossary", "tests"])

    def test_strips_whitespace_and_drops_empties(self):
        """Whitespace around names and empty parts are ignored."""
        self.assertEqual(parse_preset_names([" qwen ,, glossary,"]), ["qwen", "glossary"])


class TestAvailablePresets(unittest.TestCase):

    def test_packaged_presets(self):
        """The packaged presets and their files are discovered."""
        presets = available_presets()
        self.assertEqual(
            presets.get("qwen"), ["00-agent-conduct.md", "20-mdfs-adapter.md"])
        self.assertEqual(presets.get("glossary"), ["21-agent-terms.md"])
        # Test guides are not a preset — delivered by default instead.
        self.assertNotIn("tests", presets)


class TestInstallPresets(unittest.TestCase):

    def test_installs_glossary_with_substitutions(self):
        """The glossary template is instantiated per project."""
        with tempfile.TemporaryDirectory() as tmpdir:
            rules_dir = Path(tmpdir) / ".mdfs" / "rules"
            written = install_presets(["glossary"], rules_dir, "long-remote-tests")
            self.assertEqual(len(written), 1)
            body = (rules_dir / "21-agent-terms.md").read_text(encoding="utf-8")
            self.assertIn("# Agent Terms — long-remote-tests", body)
            self.assertIn("ID prefix for this project: LRT", body)
            self.assertNotIn("<project>", body)
            self.assertNotIn("<PREFIX>", body)

    def test_installs_qwen_without_placeholders(self):
        """The qwen preset delivers both rule files as-is."""
        with tempfile.TemporaryDirectory() as tmpdir:
            rules_dir = Path(tmpdir) / "rules"
            written = install_presets(["qwen"], rules_dir, "mdfs")
            names = sorted(p.name for p in written)
            self.assertEqual(names, ["00-agent-conduct.md", "20-mdfs-adapter.md"])
            conduct = (rules_dir / "00-agent-conduct.md").read_text(encoding="utf-8")
            self.assertIn(".mdfs/rules/21-agent-terms.md", conduct)

    def test_never_overwrites_existing_files(self):
        """Existing rules files are user edits — presets never overwrite."""
        with tempfile.TemporaryDirectory() as tmpdir:
            rules_dir = Path(tmpdir) / "rules"
            rules_dir.mkdir()
            target = rules_dir / "21-agent-terms.md"
            target.write_text("# My own glossary\n", encoding="utf-8")
            written = install_presets(["glossary"], rules_dir, "mdfs")
            self.assertEqual(written, [])
            self.assertEqual(
                target.read_text(encoding="utf-8"), "# My own glossary\n")

    def test_unknown_preset_raises_with_available_list(self):
        """An unknown name fails, naming it and the packaged presets."""
        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaises(ValueError) as ctx:
                install_presets(["nope"], tmpdir, "mdfs")
            message = str(ctx.exception)
            self.assertIn("nope", message)
            self.assertIn("qwen", message)


class TestUnpackGuides(unittest.TestCase):

    def test_delivers_guides_as_plain_copies(self):
        """The packaged guides land in the guides dir as plain copies."""
        with tempfile.TemporaryDirectory() as tmpdir:
            guides_dir = Path(tmpdir) / ".mdfs" / "guides"
            written = unpack_guides(guides_dir)
            self.assertEqual(
                sorted(p.name for p in written),
                ["README.md", "directive-cases.md", "field-acceptance-test.md"])
            body = (guides_dir / "directive-cases.md").read_text(encoding="utf-8")
            self.assertIn("# Directive Cases", body)

    def test_never_overwrites_existing_guides(self):
        """Existing guides are user edits — never overwritten."""
        with tempfile.TemporaryDirectory() as tmpdir:
            guides_dir = Path(tmpdir) / "guides"
            guides_dir.mkdir()
            target = guides_dir / "directive-cases.md"
            target.write_text("# My own cases\n", encoding="utf-8")
            written = unpack_guides(guides_dir)
            self.assertEqual(
                sorted(p.name for p in written),
                ["README.md", "field-acceptance-test.md"])
            self.assertEqual(
                target.read_text(encoding="utf-8"), "# My own cases\n")


class TestInitPresetFlag(unittest.TestCase):

    def test_init_delivers_preset(self):
        """`mdfs init --preset glossary` instantiates the template."""
        with tempfile.TemporaryDirectory() as tmpdir:
            project = Path(tmpdir) / "proj-tools"
            project.mkdir()
            cmd = InitCommand(argparse.Namespace(dir=str(project), preset=["glossary"]))
            self.assertEqual(cmd.execute(), 0)
            body = (project / ".mdfs" / "rules" / "21-agent-terms.md").read_text(
                encoding="utf-8")
            self.assertIn("# Agent Terms — proj-tools", body)
            self.assertIn("ID prefix for this project: PT", body)

    def test_init_preset_is_idempotent(self):
        """Re-running init with the same preset does not overwrite."""
        with tempfile.TemporaryDirectory() as tmpdir:
            args = argparse.Namespace(dir=tmpdir, preset=["glossary"])
            InitCommand(args).execute()
            target = Path(tmpdir) / ".mdfs" / "rules" / "21-agent-terms.md"
            target.write_text("# My own glossary\n", encoding="utf-8")
            self.assertEqual(InitCommand(args).execute(), 0)
            self.assertEqual(
                target.read_text(encoding="utf-8"), "# My own glossary\n")

    def test_init_unknown_preset_fails(self):
        """An unknown preset name fails init with exit code 1."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = InitCommand(argparse.Namespace(dir=tmpdir, preset=["nope"]))
            self.assertEqual(cmd.execute(), 1)

    def test_test_guides_are_not_a_preset(self):
        """`--preset tests` fails; the guides are delivered by default instead."""
        with tempfile.TemporaryDirectory() as tmpdir:
            project = Path(tmpdir) / "my-proj"
            project.mkdir()
            cmd = InitCommand(argparse.Namespace(dir=str(project), preset=["tests"]))
            self.assertEqual(cmd.execute(), 1)
            guides = sorted(
                p.name for p in (project / ".mdfs" / "guides").iterdir())
            self.assertEqual(
                guides,
                ["README.md", "directive-cases.md", "field-acceptance-test.md"])
            rules = sorted(
                p.name for p in (project / ".mdfs" / "rules").iterdir())
            self.assertEqual(
                rules,
                ["10-mandatory-format-rules-header.md",
                 "11-file-output-format.md",
                 "12-markdown-links-rules.md"])

    def test_init_without_preset_flag(self):
        """Without --preset init delivers core rules plus test guides."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = InitCommand(argparse.Namespace(dir=tmpdir))
            self.assertEqual(cmd.execute(), 0)
            names = sorted(p.name for p in (Path(tmpdir) / ".mdfs" / "rules").iterdir())
            self.assertEqual(
                names,
                ["10-mandatory-format-rules-header.md",
                 "11-file-output-format.md",
                 "12-markdown-links-rules.md"])
            guides = sorted(p.name for p in (Path(tmpdir) / ".mdfs" / "guides").iterdir())
            self.assertEqual(
                guides,
                ["README.md", "directive-cases.md", "field-acceptance-test.md"])


if __name__ == "__main__":
    unittest.main()
