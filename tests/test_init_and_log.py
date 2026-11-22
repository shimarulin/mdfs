"""Tests for init and log commands."""

import argparse
import tempfile
import unittest
from pathlib import Path

from mdfs.commands import InitCommand, LogCommand


class TestInit(unittest.TestCase):

    def test_creates_config(self):
        """Test that init creates .mdfsrc.yaml config file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = InitCommand(argparse.Namespace(dir=tmpdir))
            cmd.execute()
            config_file = Path(tmpdir) / ".mdfsrc.yaml"
            self.assertTrue(config_file.is_file())

    def test_seeds_core_rule_files(self):
        """Init unpacks the packaged core rules into the rules dir."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = InitCommand(argparse.Namespace(dir=tmpdir))
            cmd.execute()
            rules_dir = Path(tmpdir) / ".mdfs" / "rules"
            names = sorted(p.name for p in rules_dir.iterdir())
            self.assertEqual(
                names,
                ["10-mandatory-format-rules-header.md",
                 "11-file-output-format.md",
                 "12-markdown-links-rules.md"])
            self.assertTrue(
                all(p.read_text(encoding="utf-8").strip()
                    for p in rules_dir.iterdir()))
            # contexts/responses are still created lazily by other commands
            self.assertFalse((Path(tmpdir) / ".mdfs" / "contexts").is_dir())
            self.assertFalse((Path(tmpdir) / ".mdfs" / "responses").is_dir())

    def test_respects_configured_rules_dir(self):
        """Init seeds the configured rules_dir, not the default one."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_file = Path(tmpdir) / ".mdfsrc.yaml"
            config_file.write_text(
                'rules_dir: "custom-rules"\n', encoding="utf-8")
            cmd = InitCommand(argparse.Namespace(dir=tmpdir))
            cmd.execute()
            self.assertTrue(
                (Path(tmpdir) / "custom-rules"
                 / "11-file-output-format.md").is_file())
            self.assertFalse((Path(tmpdir) / ".mdfs" / "rules").is_dir())

    def test_does_not_overwrite_existing_rules(self):
        """Existing rule files are user edits — init never overwrites."""
        with tempfile.TemporaryDirectory() as tmpdir:
            rules_dir = Path(tmpdir) / ".mdfs" / "rules"
            rules_dir.mkdir(parents=True)
            target = rules_dir / "10-mandatory-format-rules-header.md"
            target.write_text("# My custom header\n", encoding="utf-8")
            cmd = InitCommand(argparse.Namespace(dir=tmpdir))
            cmd.execute()
            self.assertEqual(target.read_text(encoding="utf-8"),
                             "# My custom header\n")
            # The remaining core files are still seeded
            self.assertTrue(
                (rules_dir / "11-file-output-format.md").is_file())
            self.assertTrue(
                (rules_dir / "12-markdown-links-rules.md").is_file())

    def test_idempotent(self):
        """Test that init can be run multiple times safely."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = InitCommand(argparse.Namespace(dir=tmpdir))
            result1 = cmd.execute()
            result2 = cmd.execute()
            self.assertEqual(result1, 0)
            self.assertEqual(result2, 0)
            # Config file should exist
            config_file = Path(tmpdir) / ".mdfsrc.yaml"
            self.assertTrue(config_file.is_file())
            # Exactly the core rule files, no duplicates or overwrites
            rules_dir = Path(tmpdir) / ".mdfs" / "rules"
            names = sorted(p.name for p in rules_dir.iterdir())
            self.assertEqual(
                names,
                ["10-mandatory-format-rules-header.md",
                 "11-file-output-format.md",
                 "12-markdown-links-rules.md"])

    def test_saves_override_to_config(self):
        """Init with --rules-dir persists the override to .mdfsrc.yaml."""
        with tempfile.TemporaryDirectory() as tmpdir:
            cmd = InitCommand(argparse.Namespace(
                dir=tmpdir, contexts_dir=None, responses_dir=None,
                rules_dir="custom-rules"))
            cmd.execute()
            config_file = Path(tmpdir) / ".mdfsrc.yaml"
            text = config_file.read_text(encoding="utf-8")
            self.assertIn('rules_dir: "custom-rules"', text)

    def test_preserves_comments_when_saving_overrides(self):
        """Saving overrides preserves existing comments in .mdfsrc.yaml."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_file = Path(tmpdir) / ".mdfsrc.yaml"
            config_file.write_text(
                "# MDFS Configuration\n"
                "# This file configures the MDFS tool\n"
                "\n"
                "# Directory for bundled context files\n"
                'contexts_dir: ".mdfs/contexts"\n'
                "\n"
                "# Directory for LLM response files\n"
                'responses_dir: ".mdfs/responses"\n'
                "\n"
                "# Directory with rule files\n"
                'rules_dir: ".mdfs/rules"\n',
                encoding="utf-8",
            )
            cmd = InitCommand(argparse.Namespace(
                dir=tmpdir, contexts_dir=None, responses_dir=None,
                rules_dir="my-rules"))
            cmd.execute()
            text = config_file.read_text(encoding="utf-8")
            self.assertIn("# MDFS Configuration", text)
            self.assertIn("# Directory for bundled context files", text)
            self.assertIn('rules_dir: "my-rules"', text)


class TestLog(unittest.TestCase):

    def test_empty_log(self):
        """Test log command with no files - should work but find no contexts/responses."""
        with tempfile.TemporaryDirectory() as tmpdir:
            init_cmd = InitCommand(argparse.Namespace(dir=tmpdir))
            init_cmd.execute()
            # Create empty .mdfs directory structure so log can find the root
            mdfs_dir = Path(tmpdir) / ".mdfs"
            mdfs_dir.mkdir(exist_ok=True)
            (mdfs_dir / "contexts").mkdir(exist_ok=True)
            (mdfs_dir / "responses").mkdir(exist_ok=True)
            log_cmd = LogCommand(argparse.Namespace(dir=tmpdir))
            result = log_cmd.execute()
            self.assertEqual(result, 0)

    def test_log_with_files(self):
        """Test log command with context and response files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            init_cmd = InitCommand(argparse.Namespace(dir=tmpdir))
            init_cmd.execute()
            # Create directories for files
            mdfs_dir = Path(tmpdir) / ".mdfs"
            mdfs_dir.mkdir(exist_ok=True)
            contexts_dir = mdfs_dir / "contexts"
            responses_dir = mdfs_dir / "responses"
            contexts_dir.mkdir(exist_ok=True)
            responses_dir.mkdir(exist_ok=True)
            
            ctx = contexts_dir / "2025-01-15_120000__test.md"
            ctx.write_text("test", encoding="utf-8")
            resp = responses_dir / "2025-01-15_123000__test.md"
            resp.write_text("test", encoding="utf-8")
            log_cmd = LogCommand(argparse.Namespace(dir=tmpdir))
            result = log_cmd.execute()
            self.assertEqual(result, 0)

    def test_log_with_many_files(self):
        """Test log command with multiple files in both directories."""
        with tempfile.TemporaryDirectory() as tmpdir:
            init_cmd = InitCommand(argparse.Namespace(dir=tmpdir))
            init_cmd.execute()
            
            # Create directories structure
            mdfs_dir = Path(tmpdir) / ".mdfs"
            mdfs_dir.mkdir(exist_ok=True)
            contexts_dir = mdfs_dir / "contexts"
            responses_dir = mdfs_dir / "responses"
            contexts_dir.mkdir(exist_ok=True)
            responses_dir.mkdir(exist_ok=True)
            
            # Create multiple context files
            for i in range(3):
                ctx = contexts_dir / f"2025-01-15_12000{i}__context{i}.md"
                ctx.write_text(f"context {i}", encoding="utf-8")
            
            # Create multiple response files
            for i in range(3):
                resp = responses_dir / f"2025-01-15_13000{i}__response{i}.md"
                resp.write_text(f"response {i}", encoding="utf-8")
            
            log_cmd = LogCommand(argparse.Namespace(dir=tmpdir))
            result = log_cmd.execute()
            self.assertEqual(result, 0)

    def test_log_with_only_contexts(self):
        """Test log command with only context files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            init_cmd = InitCommand(argparse.Namespace(dir=tmpdir))
            init_cmd.execute()
            
            # Create directories
            mdfs_dir = Path(tmpdir) / ".mdfs"
            mdfs_dir.mkdir(exist_ok=True)
            contexts_dir = mdfs_dir / "contexts"
            responses_dir = mdfs_dir / "responses"
            contexts_dir.mkdir(exist_ok=True)
            responses_dir.mkdir(exist_ok=True)
            
            ctx = contexts_dir / "2025-01-15_120000__test.md"
            ctx.write_text("test context", encoding="utf-8")
            
            log_cmd = LogCommand(argparse.Namespace(dir=tmpdir))
            result = log_cmd.execute()
            self.assertEqual(result, 0)

    def test_log_with_only_responses(self):
        """Test log command with only response files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            init_cmd = InitCommand(argparse.Namespace(dir=tmpdir))
            init_cmd.execute()
            
            # Create directories
            mdfs_dir = Path(tmpdir) / ".mdfs"
            mdfs_dir.mkdir(exist_ok=True)
            contexts_dir = mdfs_dir / "contexts"
            responses_dir = mdfs_dir / "responses"
            contexts_dir.mkdir(exist_ok=True)
            responses_dir.mkdir(exist_ok=True)
            
            resp = responses_dir / "2025-01-15_120000__test.md"
            resp.write_text("test response", encoding="utf-8")
            
            log_cmd = LogCommand(argparse.Namespace(dir=tmpdir))
            result = log_cmd.execute()
            self.assertEqual(result, 0)


if __name__ == "__main__":
    unittest.main()
