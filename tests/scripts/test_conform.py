"""Behavioral tests for scripts/conform.py (canonical family v2 gate)."""

from __future__ import annotations

import importlib.util
import pathlib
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


VALID_SKILL_TEMPLATE = """---
name: sample-skill
description: "Use when testing skill conformance rules."
version: 1.0.0
author: "TeacherEvan, Fenrie"
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    category: software-development
    tags: [testing]
    related_skills: {related}
---

# Sample Skill

{body}
"""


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


if __name__ == "__main__":
    unittest.main(verbosity=2)
