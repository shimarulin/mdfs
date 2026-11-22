"""Tests for MDFS rules loading (.mdfs/rules/, glob-based selection)."""

import shutil
import tempfile
import unittest
from fnmatch import fnmatch
from pathlib import Path

from mdfs.core.rules import (
    CORE_RULE_GLOB,
    DATA_DIR,
    DEFAULT_RULE_GLOBS,
    Rule,
    built_in_rules,
    load_rules,
    render_rule,
    render_rules,
    resolve_rules,
)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class TestLoadRules(unittest.TestCase):
    """Selection of rule files by filename globs."""

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.rules = Path(self.tmpdir) / ".mdfs" / "rules"

    def tearDown(self):
        shutil.rmtree(self.tmpdir)

    def test_missing_rules_dir(self):
        self.assertEqual(load_rules(Path(self.tmpdir) / "nothing", ["*"]), [])

    def test_empty_patterns_select_nothing(self):
        write(self.rules / "00-format.md", "Format")
        self.assertEqual(load_rules(self.rules, []), [])

    def test_files_in_filename_order(self):
        write(self.rules / "z_last.md", "Last")
        write(self.rules / "a_first.md", "First")
        write(self.rules / "m_middle.md", "Middle")
        result = load_rules(self.rules, ["*"])
        self.assertEqual([r.name for r in result],
                         ["a_first.md", "m_middle.md", "z_last.md"])

    def test_numeric_prefixes_control_order(self):
        write(self.rules / "90-last.md", "Late")
        write(self.rules / "00-first.md", "Early")
        write(self.rules / "10-middle.md", "Middle")
        result = load_rules(self.rules, ["*"])
        self.assertEqual([r.name for r in result],
                         ["00-first.md", "10-middle.md", "90-last.md"])

    def test_default_globs_select_reserved_ranges(self):
        """Default selection covers the 0x/1x/2x ranges, nothing else."""
        write(self.rules / "00-format.md", "Format")
        write(self.rules / "10-style.md", "Style")
        write(self.rules / "20-domain.md", "Domain")
        write(self.rules / "30-notes.md", "Notes")
        result = load_rules(self.rules, DEFAULT_RULE_GLOBS)
        self.assertEqual([r.name for r in result],
                         ["00-format.md", "10-style.md", "20-domain.md"])

    def test_multiple_globs_are_unioned(self):
        write(self.rules / "00-format.md", "Format")
        write(self.rules / "10-style.md", "Style")
        write(self.rules / "20-domain.md", "Domain")
        result = load_rules(self.rules, ["00-*", "1*"])
        self.assertEqual([r.name for r in result],
                         ["00-format.md", "10-style.md"])

    def test_star_glob_selects_everything(self):
        write(self.rules / "00-format.md", "Format")
        write(self.rules / "10-style.md", "Style")
        write(self.rules / "notes.md", "Notes")
        result = load_rules(self.rules, ["*"])
        self.assertEqual(len(result), 3)

    def test_no_match_selects_nothing(self):
        write(self.rules / "10-style.md", "Style")
        self.assertEqual(load_rules(self.rules, ["2*"]), [])

    def test_non_md_and_empty_files_skipped(self):
        write(self.rules / "notes.txt", "Not a rule")
        write(self.rules / "empty.md", "")
        write(self.rules / "10-style.md", "Style")
        result = load_rules(self.rules, ["*"])
        self.assertEqual([r.name for r in result], ["10-style.md"])

    def test_bodies_stripped(self):
        write(self.rules / "10-style.md", "\n  Style body  \n")
        result = load_rules(self.rules, ["*"])
        self.assertEqual(result[0].body, "Style body")


class TestBuiltInRules(unittest.TestCase):
    """The packaged core: mdfs/data files in the 1x-* range."""

    def test_matches_packaged_files(self):
        rules = built_in_rules()
        names = [r.name for r in rules]
        # Filename order, every name inside the core range
        self.assertEqual(names, sorted(names))
        for rule in rules:
            self.assertTrue(fnmatch(rule.name, CORE_RULE_GLOB))
            packaged = (DATA_DIR / rule.name).read_text(encoding="utf-8")
            self.assertEqual(rule.body, packaged.strip())

    def test_known_core_files_present(self):
        names = [r.name for r in built_in_rules()]
        self.assertIn("10-mandatory-format-rules-header.md", names)
        self.assertIn("11-file-output-format.md", names)
        self.assertIn("12-markdown-links-rules.md", names)

    def test_packaged_files_exist(self):
        """The core files are real files in mdfs/data/ (package data)."""
        for name in ("10-mandatory-format-rules-header.md",
                     "11-file-output-format.md",
                     "12-markdown-links-rules.md"):
            self.assertTrue((DATA_DIR / name).is_file())
            self.assertIn(name, [r.name for r in built_in_rules()])


class TestRenderRule(unittest.TestCase):

    def test_render_rule_wraps_body_in_markers(self):
        rule = Rule(name="10-style.md", body="# Style\n- item")
        result = render_rule(rule)
        self.assertEqual(
            result,
            '<!-- mdfs:rule:start name="10-style.md" -->\n'
            "# Style\n- item\n"
            '<!-- mdfs:rule:end name="10-style.md" -->',
        )


class TestRenderRules(unittest.TestCase):

    def test_render_wraps_each_rule_in_markers(self):
        rules = [Rule(name="one.md", body="Rule one"),
                 Rule(name="two.md", body="Rule two")]
        result = render_rules(rules)
        self.assertEqual(
            result,
            '<!-- mdfs:rule:start name="one.md" -->\n'
            "Rule one\n"
            '<!-- mdfs:rule:end name="one.md" -->\n'
            "\n"
            '<!-- mdfs:rule:start name="two.md" -->\n'
            "Rule two\n"
            '<!-- mdfs:rule:end name="two.md" -->',
        )

    def test_render_empty_list(self):
        self.assertEqual(render_rules([]), "")


class TestResolveRules(unittest.TestCase):
    """Project rules arranged around the packaged 1x-* core."""

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.rules = Path(self.tmpdir) / ".mdfs" / "rules"

    def tearDown(self):
        shutil.rmtree(self.tmpdir)

    def test_missing_dir_yields_core_only(self):
        result = resolve_rules(self.rules, DEFAULT_RULE_GLOBS)
        self.assertIn('name="10-mandatory-format-rules-header.md"', result)
        self.assertIn('name="11-file-output-format.md"', result)
        self.assertIn('name="12-markdown-links-rules.md"', result)

    def test_project_0x_goes_before_core(self):
        write(self.rules / "00-style.md", "Style rule")
        result = resolve_rules(self.rules, DEFAULT_RULE_GLOBS)
        self.assertIn("Style rule", result)
        self.assertLess(result.find('name="00-style.md"'),
                        result.find('name="10-mandatory-format-rules-header.md"'))

    def test_project_2x_goes_after_core(self):
        write(self.rules / "20-extra.md", "Extra rule")
        result = resolve_rules(self.rules, DEFAULT_RULE_GLOBS)
        self.assertIn("Extra rule", result)
        self.assertGreater(result.find('name="20-extra.md"'),
                           result.find('name="12-markdown-links-rules.md"'))

    def test_project_1x_replaces_core(self):
        """Any project 1x-* rule replaces the whole packaged core."""
        write(self.rules / "10-custom.md", "Custom core rule")
        result = resolve_rules(self.rules, DEFAULT_RULE_GLOBS)
        self.assertIn("Custom core rule", result)
        self.assertNotIn("MANDATORY FORMAT RULES", result)
        self.assertNotIn("File Output Rules", result)
        self.assertNotIn("Markdown Link Rules", result)

    def test_full_arrangement_order(self):
        write(self.rules / "00-first.md", "First project rule")
        write(self.rules / "20-last.md", "Last project rule")
        result = resolve_rules(self.rules, DEFAULT_RULE_GLOBS)
        head = result.find("First project rule")
        core = result.find("File Output Rules")
        tail = result.find("Last project rule")
        self.assertLess(head, core)
        self.assertLess(core, tail)

    def test_out_of_range_selected_rules_follow_2x(self):
        write(self.rules / "20-extra.md", "Extra rule")
        write(self.rules / "30-notes.md", "Notes rule")
        result = resolve_rules(self.rules, ["2[0-9]-*", "3*"])
        self.assertLess(result.find("Extra rule"), result.find("Notes rule"))
        self.assertIn("File Output Rules", result)

    def test_unselected_ranges_excluded_but_core_kept(self):
        write(self.rules / "00-style.md", "Style rule")
        write(self.rules / "20-extra.md", "Extra rule")
        result = resolve_rules(self.rules, ["0[0-9]-*"])
        self.assertIn("Style rule", result)
        self.assertNotIn("Extra rule", result)
        # The packaged core is always included
        self.assertIn("File Output Rules", result)

    def test_cli_glob_selection_extends_default(self):
        write(self.rules / "90-anything.md", "Anything rule")
        result = resolve_rules(self.rules, [*DEFAULT_RULE_GLOBS, "9*"])
        self.assertIn("Anything rule", result)
        self.assertGreater(result.find("Anything rule"),
                           result.find("File Output Rules"))


if __name__ == "__main__":
    unittest.main()
