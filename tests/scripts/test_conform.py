"""Behavioral tests for scripts/conform.py (canonical family v2 gate)."""

from __future__ import annotations

import importlib.util
import pathlib
import re
import shutil
import tempfile
import unittest
from types import ModuleType

REPO = pathlib.Path(__file__).resolve().parents[2]
CONFORM_PATH = REPO / "scripts" / "conform.py"


def _load_conform() -> ModuleType:
    spec = importlib.util.spec_from_file_location("conform", CONFORM_PATH)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestConformCanonicalRepo(unittest.TestCase):
    """Verify the canonical copy passes self-digest and repo checks."""

    conform: ModuleType

    @classmethod
    def setUpClass(cls) -> None:
        cls.conform = _load_conform()

    def test_self_digest_matches_pinned_constant(self) -> None:
        self.assertEqual(
            self.conform.self_digest(),
            self.conform.CANONICAL_SHA256,
        )

    def test_repo_passes_conformance(self) -> None:
        self.assertEqual(self.conform.check(REPO), [])


class TestConformBehavior(unittest.TestCase):
    """Verify negative and edge-case validation rules in conform.py."""

    conform: ModuleType

    @classmethod
    def setUpClass(cls) -> None:
        cls.conform = _load_conform()

    def setUp(self) -> None:
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="conform-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        (self.tmp / "references").mkdir()
        (self.tmp / "templates").mkdir()
        (self.tmp / "scripts").mkdir()
        (self.tmp / "references" / "ok.md").write_text("# ok\n", encoding="utf-8")
        (self.tmp / "templates" / "out.html").write_text("<html></html>\n")
        (self.tmp / "scripts" / "tool.py").write_text("print(1)\n")

    def _write_skill(
        self,
        *,
        related: str = "[surgical-audit, surgical-implementation]",
        author: str = '"TeacherEvan, Fenrie"',
        category: str | None = "software-development",
        body: str = "See references/ok.md, templates/out.html, scripts/tool.py.",
    ) -> None:
        cat_line = f"    category: {category}\n" if category is not None else ""
        text = (
            "---\n"
            "name: sample-skill\n"
            'description: "Use when testing skill conformance rules."\n'
            "version: 1.0.0\n"
            f"author: {author}\n"
            "license: MIT\n"
            "platforms: [linux, macos, windows]\n"
            "metadata:\n"
            "  hermes:\n"
            f"{cat_line}"
            "    tags: [testing]\n"
            f"    related_skills: {related}\n"
            "---\n\n"
            "# Sample Skill\n\n"
            f"{body}\n"
        )
        (self.tmp / "SKILL.md").write_text(text, encoding="utf-8")

    def test_rejects_colon_and_slash_in_related_skills(self) -> None:
        self._write_skill(related="[superpowers:executing-plans, foo/bar]")
        problems = self.conform.check(self.tmp)
        self.assertTrue(
            any("bare portable id" in p for p in problems),
            f"Expected bare id error, got: {problems}",
        )

    def test_requires_category(self) -> None:
        self._write_skill(category=None)
        problems = self.conform.check(self.tmp)
        self.assertTrue(
            any("category" in p for p in problems),
            f"Expected category error, got: {problems}",
        )

    def test_rejects_unquoted_comma_author(self) -> None:
        self._write_skill(author="TeacherEvan, Fenrie")
        problems = self.conform.check(self.tmp)
        self.assertTrue(
            any("author containing commas" in p for p in problems),
            f"Expected author quoting error, got: {problems}",
        )

    def test_rejects_missing_template_and_script_paths(self) -> None:
        self._write_skill(
            body=(
                "Use templates/missing.json and scripts/nope.py; "
                "ignore ~/.hermes/skills/other/scripts/nope.py and templates/*.html."
            )
        )
        problems = self.conform.check(self.tmp)
        self.assertTrue(any("templates/missing.json" in p for p in problems))
        self.assertTrue(any("scripts/nope.py" in p for p in problems))
        self.assertFalse(any("*.html" in p for p in problems))

    def test_passes_valid_skill_with_glob_and_prefixed_refs(self) -> None:
        self._write_skill(
            body=(
                "Valid refs: references/ok.md templates/out.html scripts/tool.py. "
                "Globs: templates/*.html scripts/*.py. "
                "External: ~/.hermes/skills/x/scripts/external.py"
            )
        )
        self.assertEqual(self.conform.check(self.tmp), [])

    def test_fallback_parser_matches_skill_md_and_block_lists(self) -> None:
        text = (REPO / "SKILL.md").read_text(encoding="utf-8")
        close = re.search(r"\n---\s*(?:\n|$)", text[3:])
        assert close is not None
        raw_fm = text[3 : close.start() + 3]
        parsed = self.conform._parse_frontmatter_fallback(raw_fm)
        self.assertEqual(self.conform._check_metadata(parsed, raw_fm), [])

        block_fm = (
            "name: block-skill\n"
            'description: "Use when testing block YAML lists."\n'
            "version: 1.2.3\n"
            'author: "Alice, Bob"\n'
            "license: MIT\n"
            "platforms:\n"
            "  - linux\n"
            "  - macos\n"
            "metadata:\n"
            "  hermes:\n"
            "    category: software-development\n"
            "    tags:\n"
            "      - testing\n"
            "    related_skills:\n"
            "      - surgical-audit\n"
        )
        parsed_block = self.conform._parse_frontmatter_fallback(block_fm)
        self.assertEqual(parsed_block["platforms"], ["linux", "macos"])
        self.assertEqual(self.conform._check_metadata(parsed_block, block_fm), [])

    def test_rejects_long_description_and_non_semver(self) -> None:
        long_desc = "Use when " + ("a" * 60) + "."
        text = (
            "---\n"
            "name: bad-skill\n"
            f'description: "{long_desc}"\n'
            "version: v1.0\n"
            'author: "Alice"\n'
            "license: MIT\n"
            "platforms: [linux]\n"
            "metadata:\n"
            "  hermes:\n"
            "    category: software-development\n"
            "    tags: [testing]\n"
            "    related_skills: [surgical-audit]\n"
            "---\n\n# Bad\n"
        )
        (self.tmp / "SKILL.md").write_text(text, encoding="utf-8")
        problems = self.conform.check(self.tmp)
        self.assertTrue(any("description is" in p for p in problems))
        self.assertTrue(any("version is not SemVer" in p for p in problems))

    def test_rejects_nested_skill_md_and_missing_skill_md(self) -> None:
        empty_dir = self.tmp / "empty"
        empty_dir.mkdir()
        self.assertTrue(any("no SKILL.md" in p for p in self.conform.check(empty_dir)))

        self._write_skill()
        nested = self.tmp / "sub" / "SKILL.md"
        nested.parent.mkdir()
        nested.write_text("# nested\n", encoding="utf-8")
        problems = self.conform.check(self.tmp)
        self.assertTrue(any("nested SKILL.md" in p for p in problems))


if __name__ == "__main__":
    unittest.main(verbosity=2)
