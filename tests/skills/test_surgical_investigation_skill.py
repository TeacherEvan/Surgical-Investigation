"""
Tests for the surgical-investigation skill.

Validates that the skill file and template meet the authoring standards
and contain all required sections, frontmatter fields, and structural elements.

Run:  python -m pytest tests/ -v
       or:  python tests/skills/test_surgical_investigation_skill.py -v
"""

import json
import pathlib
import re
import unittest
from typing import Any

import jsonschema

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
SKILL_PATH = REPO_ROOT / "SKILL.md"
AGENTS_MD_PATH = REPO_ROOT / "AGENTS.md"
TEMPLATES_DIR = REPO_ROOT / "templates"
REFERENCES_DIR = REPO_ROOT / "references"
DOCS_DIR = REPO_ROOT / "docs"
HTML_TEMPLATE_PATH = TEMPLATES_DIR / "report.html"
JSON_TEMPLATE_PATH = TEMPLATES_DIR / "report.json"
MD_TEMPLATE_PATH = TEMPLATES_DIR / "report.md"
SARIF_TEMPLATE_PATH = TEMPLATES_DIR / "report.sarif"
TEMPLATE_PATH = HTML_TEMPLATE_PATH


def _parse_frontmatter(content: str) -> tuple[dict[str, Any], str]:
    """Parse YAML frontmatter with pyyaml, falling back to regex."""
    assert content.startswith("---"), "SKILL.md must start with ---"
    m = re.search(r"\n---\s*\n", content[3:])
    assert m, "Frontmatter must close with ---"
    raw_fm = content[3 : m.start() + 3]
    body = content[m.start() + 3 :]
    fm: dict[str, Any]
    try:
        import yaml

        loaded = yaml.safe_load(raw_fm)
        assert isinstance(loaded, dict), "Frontmatter YAML must parse to a mapping"
        fm = loaded
    except ImportError:
        fm = {}
        for line in raw_fm.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if ":" in line:
                key, val = line.split(":", 1)
                key = key.strip()
                val = val.strip().strip('"').strip("'")
                if val.startswith("[") and val.endswith("]"):
                    items = [
                        x.strip().strip('"').strip("'")
                        for x in val[1:-1].split(",")
                        if x.strip()
                    ]
                    fm[key] = items
                elif val:
                    fm[key] = val
        tags_match = re.search(r"tags:\s*\[(.*?)\]", raw_fm)
        skills_match = re.search(r"related_skills:\s*\[(.*?)\]", raw_fm)
        tags_raw = tags_match.group(1).split(",") if tags_match else []
        skills_raw = skills_match.group(1).split(",") if skills_match else []
        fm["metadata"] = {
            "hermes": {
                "tags": [t.strip() for t in tags_raw if t.strip()],
                "related_skills": [s.strip() for s in skills_raw if s.strip()],
            }
        }
    return fm, body


class TestFrontmatter(unittest.TestCase):
    """Validate SKILL.md frontmatter meets authoring standards."""

    content: str
    fm: dict[str, Any]
    body: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.content = SKILL_PATH.read_text(encoding="utf-8")
        cls.fm, cls.body = _parse_frontmatter(cls.content)

    def test_starts_with_dashdash(self) -> None:
        self.assertTrue(self.content.startswith("---"), "Must start at byte 0 with ---")

    def test_name_present(self) -> None:
        self.assertIn("name", self.fm, "Missing 'name' field")

    def test_name_format(self) -> None:
        name = self.fm["name"]
        self.assertIsInstance(name, str)
        msg = f"name must be lowercase-hyphenated: {name!r}"
        self.assertTrue(re.match(r"^[a-z0-9-]+$", name), msg)
        self.assertLessEqual(len(name), 64, f"name too long: {len(name)} > 64")

    def test_name_is_surgical_investigation(self) -> None:
        self.assertEqual(self.fm["name"], "surgical-investigation")

    def test_description_present(self) -> None:
        self.assertIn("description", self.fm, "Missing 'description' field")

    def test_description_length(self) -> None:
        desc = self.fm["description"]
        msg = f"description too long: {len(desc)} > 60 chars"
        self.assertLessEqual(len(desc), 60, msg)

    def test_description_starts_with_use_when(self) -> None:
        desc = self.fm["description"]
        msg = "description must start with 'Use when...'"
        self.assertTrue(desc.startswith("Use when"), msg)

    def test_description_ends_with_period(self) -> None:
        msg = "description must end with a period"
        self.assertTrue(self.fm["description"].endswith("."), msg)

    def test_description_no_marketing_words(self) -> None:
        desc = self.fm["description"].lower()
        marketing = ["powerful", "comprehensive", "seamless", "advanced"]
        for word in marketing:
            self.assertNotIn(word, desc, f"description contains marketing word: {word}")

    def test_version_present(self) -> None:
        self.assertIn("version", self.fm, "Missing 'version' field")

    def test_version_semver(self) -> None:
        ver = self.fm["version"]
        self.assertIsInstance(ver, str)
        msg = f"version not semver: {ver!r}"
        self.assertTrue(re.match(r"^\d+\.\d+\.\d+$", ver), msg)

    def test_author_present(self) -> None:
        self.assertIn("author", self.fm, "Missing 'author' field")

    def test_author_credits_human(self) -> None:
        author = self.fm["author"]
        self.assertIn("TeacherEvan", author, "author must credit TeacherEvan")
        self.assertIn("Fenrie", author, "author must credit Fenrie (the human)")

    def test_license_present(self) -> None:
        self.assertIn("license", self.fm, "Missing 'license' field")
        self.assertEqual(self.fm["license"], "MIT", "license should be MIT")

    def test_platforms_present(self) -> None:
        self.assertIn("platforms", self.fm, "Missing 'platforms' field")
        self.assertIsInstance(self.fm["platforms"], list)
        self.assertTrue(len(self.fm["platforms"]) > 0, "platforms must not be empty")

    def test_metadata_hermes_tags(self) -> None:
        meta = self.fm.get("metadata", {})
        hermes = meta.get("hermes", {})
        self.assertIn("tags", hermes, "metadata.hermes.tags is required")
        self.assertIsInstance(hermes["tags"], list)
        self.assertTrue(len(hermes["tags"]) > 0, "tags must not be empty")
        cat_msg = "metadata.hermes.category must be software-development"
        self.assertEqual(hermes.get("category"), "software-development", cat_msg)
        tags_lower = [t.lower() for t in hermes["tags"]]
        wanted = ("surgical-investigation", "investigation")
        tag_msg = f"tags missing investigation tag: {hermes['tags']}"
        self.assertTrue(any(t in tags_lower for t in wanted), tag_msg)

    def test_skill_size(self) -> None:
        line_count = len(self.content.splitlines())
        byte_size = len(self.content.encode("utf-8"))
        self.assertLessEqual(line_count, 300, f"SKILL.md too long: {line_count}")
        self.assertLessEqual(byte_size, 20 * 1024, f"SKILL.md too large: {byte_size}")

    def test_agents_md_present(self) -> None:
        self.assertTrue(AGENTS_MD_PATH.is_file(), "Root AGENTS.md is required")


class TestBodyStructure(unittest.TestCase):
    """Validate SKILL.md body contains all required sections."""

    content: str
    fm: dict[str, Any]
    body: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.content = SKILL_PATH.read_text(encoding="utf-8")
        cls.fm, cls.body = _parse_frontmatter(cls.content)

    def test_mode_selection_section(self) -> None:
        self.assertIn("Mode Selection", self.body, "Missing Mode Selection section")

    def test_when_not_to_use_section(self) -> None:
        self.assertIn("When Not to Use", self.body, "Missing When Not to Use section")

    def test_skill_structure_section(self) -> None:
        self.assertIn("Skill Structure", self.body, "Missing Skill Structure section")

    def test_author_section(self) -> None:
        self.assertIn("Author", self.body, "Missing Author section")

    def test_license_section(self) -> None:
        self.assertIn("License", self.body, "Missing License section")

    def test_scope_definition_section(self) -> None:
        msg = "Missing Scope Definition section"
        self.assertIn("Scope Definition", self.body, msg)

    def test_mission_verification_section(self) -> None:
        msg = "Missing Mission Verification section"
        self.assertIn("Mission Verification", self.body, msg)

    def test_dependency_audit_section(self) -> None:
        msg = "Missing Dependency Audit section"
        self.assertIn("Dependency Audit", self.body, msg)

    def test_best_practices_section(self) -> None:
        msg = "Missing Engineering Best Practices section"
        self.assertIn("Best Practices", self.body, msg)

    def test_optimality_section(self) -> None:
        msg = "Missing Implementation Optimality section"
        self.assertIn("Optimality", self.body, msg)

    def test_agent_files_audit_section(self) -> None:
        msg = "Missing Agent Files and Documentation Audit section"
        self.assertIn("Agent Files", self.body, msg)

    def test_external_sources_section(self) -> None:
        msg = "Missing External Source Investigation section"
        self.assertIn("External Source", self.body, msg)

    def test_mermaid_content(self) -> None:
        self.assertIn("Mermaid", self.body, "Missing Mermaid diagram guidance")

    def test_investigator_mode_section(self) -> None:
        msg = "Missing Investigator Mode section"
        self.assertIn("Investigator Mode", self.body, msg)

    def test_project_manager_mode_section(self) -> None:
        msg = "Missing Project-Manager Mode section"
        self.assertIn("Project-Manager Mode", self.body, msg)

    def test_yolo_mode_mentioned(self) -> None:
        has_yolo = "YOLO" in self.body or "YOLO mode" in self.body
        self.assertTrue(has_yolo, "Must mention YOLO mode")

    def test_recording_findings_section(self) -> None:
        msg = "Missing Recording Findings section"
        self.assertIn("Recording Findings", self.body, msg)

    def test_subagent_guidance(self) -> None:
        has_subagent = (
            "Use subagents" in self.body
            or "dispatch subagents" in self.body
            or "parallel subagents" in self.body
        )
        self.assertTrue(has_subagent, "Missing subagent usage guidance")

    def test_edge_cases_section(self) -> None:
        self.assertIn("Edge Cases", self.body, "Missing Edge Cases section")

    def test_completion_phrase(self) -> None:
        msg = "Must include exact completion phrase for Project-Manager mode"
        self.assertIn("This was the best I can do!", self.body, msg)

    def test_recommendation_guidance(self) -> None:
        lower = self.body.lower()
        has_feature_recs = (
            "features the project should add" in self.body
            or "Request Features" in self.body
            or "interactive features" in lower
            or "feature recommendations" in lower
        )
        self.assertTrue(
            has_feature_recs, "Must include feature recommendation guidance"
        )

    def test_no_machine_local_paths(self) -> None:
        pattern = re.compile(r"/(?:home|Users)/(?!<user>|linuxbrew\b)[A-Za-z0-9._-]+/")
        targets: list[pathlib.Path] = [
            SKILL_PATH,
            REPO_ROOT / "README.md",
            AGENTS_MD_PATH,
            *sorted(REFERENCES_DIR.glob("*.md")),
            *sorted(p for p in TEMPLATES_DIR.iterdir() if p.is_file()),
            *sorted(DOCS_DIR.rglob("*.md")),
            *sorted((REPO_ROOT / "tests").rglob("*.py")),
        ]
        hits: list[str] = []
        for path in targets:
            text = path.read_text(encoding="utf-8")
            for match in pattern.findall(text):
                hits.append(f"{path.relative_to(REPO_ROOT)}: {match}")
        self.assertEqual(hits, [], f"Repo contains machine-local paths: {hits}")

    def test_stand_first_instruction(self) -> None:
        lower = self.body.lower()
        has_prompt = "Prompt First" in self.body or "stand first" in lower
        has_mode = "mode selection" in lower and "first" in lower
        msg = "Must prompt before acting (mode selection first)"
        self.assertTrue(has_prompt or has_mode, msg)

    def test_clarification_triggers(self) -> None:
        lower = self.body.lower()
        has_triggers = (
            "Stop and ask" in self.body
            or "STOP and ask" in self.body
            or "ask if" in lower
        )
        msg = "Must include clarification triggers for unclear scope"
        self.assertTrue(has_triggers, msg)

    def test_step_7_heading_intact(self) -> None:
        expected = (
            "### Step 7: External Source Investigation & Step 7.5: Output Formats"
        )
        self.assertIn(expected, self.body.splitlines())


class TestQuickReference(unittest.TestCase):
    """Validate Quick Reference table is present and well-formed."""

    content: str
    body: str

    @classmethod
    def setUpClass(cls) -> None:
        content = SKILL_PATH.read_text(encoding="utf-8")
        m = re.search(r"\n---\s*\n", content[3:])
        assert m is not None, "Frontmatter must close with ---"
        cls.content = content
        cls.body = content[m.start() + 3 :]

    def test_quick_reference_table_present(self) -> None:
        msg = "Missing Quick Reference table header"
        self.assertIn("| Step | Action |", self.body, msg)

    def test_quick_reference_has_steps(self) -> None:
        self.assertIn("Mode Selection", self.body)
        self.assertIn("Scope Definition", self.body)


class TestTemplateFile(unittest.TestCase):
    """Validate the HTML report template."""

    content: str

    @classmethod
    def setUpClass(cls) -> None:
        assert TEMPLATE_PATH.is_file(), f"Template missing: {TEMPLATE_PATH}"
        cls.content = TEMPLATE_PATH.read_text(encoding="utf-8")

    def test_template_exists(self) -> None:
        self.assertTrue(TEMPLATE_PATH.exists(), "report.html template must exist")

    def test_template_is_html(self) -> None:
        self.assertIn("<!DOCTYPE html>", self.content, "Must be valid HTML5")

    def test_template_has_mermaid_script(self) -> None:
        msg = "Template must include Mermaid JS integration"
        self.assertIn("mermaid", self.content.lower(), msg)

    def test_template_has_placeholder_project_name(self) -> None:
        msg = "Template must use [PROJECT NAME] placeholder"
        self.assertIn("[PROJECT NAME]", self.content, msg)

    def test_template_has_placeholder_date(self) -> None:
        self.assertIn("[DATE]", self.content, "Template must use [DATE] placeholder")

    def test_template_has_implement_button(self) -> None:
        msg = "Template must have the IMPLEMENT button"
        self.assertIn("IMPLEMENT FINDINGS/RECOMMENDATIONS", self.content, msg)

    def test_template_has_followup_button(self) -> None:
        lower = self.content.lower()
        has_followup = "follow-up" in lower or "followup" in lower
        msg = "Template must have a follow-up request mechanism"
        self.assertTrue(has_followup, msg)

    def test_template_dark_theme(self) -> None:
        css = self.content.lower()
        has_dark = any(kw in css for kw in ["#0d1117", "dark", "var(--bg)"])
        self.assertTrue(has_dark, "Template should have dark theme styling")

    def test_template_has_modal(self) -> None:
        msg = "Template should include a modal for follow-up requests"
        self.assertIn("modal", self.content.lower(), msg)

    def test_all_templates_exist(self) -> None:
        paths = [
            HTML_TEMPLATE_PATH,
            JSON_TEMPLATE_PATH,
            MD_TEMPLATE_PATH,
            SARIF_TEMPLATE_PATH,
        ]
        for path in paths:
            self.assertTrue(path.exists(), f"Missing template: {path.name}")

    def test_json_template_valid_json(self) -> None:
        data = json.loads(JSON_TEMPLATE_PATH.read_text(encoding="utf-8"))
        self.assertIn("project", data)
        self.assertIn("mission", data)
        self.assertIn("dependencies", data)
        self.assertIn("practices", data)
        self.assertIn("optimality", data)
        self.assertIn("recommendations", data)
        self.assertIn("diagrams", data)

    def test_json_template_size_under_limit(self) -> None:
        size = len(JSON_TEMPLATE_PATH.read_text(encoding="utf-8"))
        self.assertLessEqual(size, 50_000, f"JSON template too large: {size}")

    def test_markdown_template_structure(self) -> None:
        md = MD_TEMPLATE_PATH.read_text(encoding="utf-8")
        self.assertIn("# Surgical Investigation Report", md)
        self.assertIn("## 🎯 Project Mission", md)
        self.assertIn("## 📦 Dependencies Audit", md)
        self.assertIn("## ⚙️ Engineering Best Practices Assessment", md)
        self.assertIn("## 📊 Implementation Optimality", md)
        self.assertIn("## 📐 Architecture Diagrams", md)
        self.assertIn("```mermaid", md)

    def test_markdown_template_size_under_limit(self) -> None:
        size = len(MD_TEMPLATE_PATH.read_text(encoding="utf-8"))
        self.assertLessEqual(size, 50_000, f"Markdown template too large: {size}")

    def test_sarif_template_valid_json(self) -> None:
        sarif = json.loads(SARIF_TEMPLATE_PATH.read_text(encoding="utf-8"))
        self.assertEqual(sarif.get("version"), "2.1.0")
        self.assertTrue(len(sarif.get("runs", [])) > 0)
        driver = sarif["runs"][0]["tool"]["driver"]
        self.assertEqual(driver["name"], "Surgical-Investigation")
        rule_ids = [r["id"] for r in driver.get("rules", [])]
        self.assertIn("DEPENDENCY-AUDIT", rule_ids)
        self.assertIn("RECOMMENDATION", rule_ids)

    def test_sarif_template_size_under_limit(self) -> None:
        size = len(SARIF_TEMPLATE_PATH.read_text(encoding="utf-8"))
        self.assertLessEqual(size, 50_000, f"SARIF template too large: {size}")


class TestRelatedSkills(unittest.TestCase):
    """related_skills must be portable bare names across all installs."""

    content: str
    fm: dict[str, Any]
    body: str
    related: list[str]

    @classmethod
    def setUpClass(cls) -> None:
        cls.content = SKILL_PATH.read_text(encoding="utf-8")
        cls.fm, cls.body = _parse_frontmatter(cls.content)
        hermes = cls.fm.get("metadata", {}).get("hermes", {})
        cls.related = hermes.get("related_skills", [])

    def test_related_skills_is_a_non_empty_list(self) -> None:
        self.assertIsInstance(self.related, list)
        self.assertTrue(self.related, "related_skills must not be empty")

    def test_no_plugin_qualified_names(self) -> None:
        for name in self.related:
            msg = f"plugin-qualified name is not portable: {name!r}"
            self.assertNotIn(":", name, msg)

    def test_names_are_lowercase_hyphenated(self) -> None:
        for name in self.related:
            msg = f"not a portable skill id: {name!r}"
            self.assertRegex(name, r"^[a-z0-9-]+$", msg)

    def test_includes_the_family_predecessor(self) -> None:
        msg = "Investigation feeds surgical-implementation; link must exist"
        self.assertIn("surgical-implementation", self.related, msg)


class TestIntegration(unittest.TestCase):
    """Integration tests — verify the skill as a whole is coherent."""

    content: str
    fm: dict[str, Any]
    body: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.content = SKILL_PATH.read_text(encoding="utf-8")
        cls.fm, cls.body = _parse_frontmatter(cls.content)

    def test_investigator_builds_report(self) -> None:
        """Documented behavior: Investigator mode generates HTML report."""
        has_html = "HTML report" in self.body and "Investigator" in self.body
        has_report = "report" in self.body.lower() and "Investigator" in self.body
        msg = "Investigator mode must document HTML report generation"
        self.assertTrue(has_html or has_report, msg)

    def test_project_manager_does_not_generate_report(self) -> None:
        """Project-Manager mode must explicitly NOT generate a report."""
        pm_section = self.body.split("Project-Manager Mode")
        self.assertTrue(len(pm_section) > 1, "Must have a Project-Manager Mode section")
        raw_pm = pm_section[1]
        pm_body = raw_pm.split("---")[0] if "---" in raw_pm else raw_pm
        pm_lower = pm_body.lower()
        skips = (
            "NO report" in pm_body or "skip" in pm_lower or "not generate" in pm_lower
        )
        msg = "Project-Manager mode must state it skips the HTML report"
        self.assertTrue(skips, msg)

    def test_both_modes_share_investigation(self) -> None:
        """Both modes must share the same 7-step investigation flow."""
        steps = [
            "Scope Definition",
            "Mission Verification",
            "Dependency Audit",
            "Best Practices",
            "Optimality",
            "Agent Files",
            "External Source",
        ]
        steps_mentioned = sum(1 for s in steps if s in self.body)
        msg = f"Shared investigation: only {steps_mentioned}/7 steps found"
        self.assertGreaterEqual(steps_mentioned, 5, msg)


class TestNewFeatures(unittest.TestCase):
    """Tests for strategy system, cache, refinement, formats, composition."""

    content: str
    fm: dict[str, Any]
    body: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.content = SKILL_PATH.read_text(encoding="utf-8")
        cls.fm, cls.body = _parse_frontmatter(cls.content)

    def test_version_is_1_1_0_or_later(self) -> None:
        ver = str(self.fm.get("version", ""))
        match = re.match(r"^(\d+)\.(\d+)\.\d+$", ver)
        self.assertIsNotNone(match, f"version not semver: {ver}")
        assert match is not None
        major, minor = int(match.group(1)), int(match.group(2))
        msg = f"Expected version >= 1.5.0, got {ver}"
        self.assertGreaterEqual((major, minor), (1, 5), msg)
        pyproject = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn(f'version = "{ver}"', pyproject)
        agents_md = AGENTS_MD_PATH.read_text(encoding="utf-8")
        self.assertIn(f"v{ver}", agents_md)
        sarif_ref = (REFERENCES_DIR / "sarif-schema.md").read_text(encoding="utf-8")
        self.assertIn(f'"version": "{ver}"', sarif_ref)

    def test_search_strategy_selection_step(self) -> None:
        msg = "Missing Step 0.5 (Search Strategy Selection)"
        self.assertIn("Step 0.5", self.body, msg)
        self.assertIn("Search Strategy", self.body, "Missing Search Strategy section")

    def test_eight_strategies_documented(self) -> None:
        strategies = [
            "codebase-first",
            "targeted-docs",
            "error-driven",
            "rule-id-driven",
            "cve-driven",
            "pattern-driven",
            "community-pulse",
            "full-sweep",
        ]
        for strategy in strategies:
            self.assertIn(strategy, self.body, f"Strategy '{strategy}' not documented")

    def test_strategy_budget_documented(self) -> None:
        lower = self.body.lower()
        has_budget = "budget" in lower or "subagent" in lower
        self.assertTrue(has_budget, "Search budget/reference missing")

    def test_search_budgets_table(self) -> None:
        ref = (REFERENCES_DIR / "search-strategy-system.md").read_text(encoding="utf-8")
        header = "## Search Budgets (Per Strategy)"
        self.assertIn(header, ref)
        section = ref.split(header, 1)[1].split("\n---\n", 1)[0]
        self.assertIn(
            "| Strategy | Max Subagents | Max Sources | Time Budget |", section
        )
        for strategy in (
            "codebase-first",
            "targeted-docs",
            "error-driven",
            "rule-id-driven",
            "cve-driven",
            "pattern-driven",
            "community-pulse",
            "full-sweep",
        ):
            self.assertIn(f"`{strategy}`", section)

    def test_incremental_cache_reference(self) -> None:
        self.assertIn("Step 0.7", self.body, "Missing Step 0.7 (Incremental Cache)")
        self.assertIn("cache", self.body.lower(), "Cache system not mentioned")

    def test_quick_search_mode(self) -> None:
        self.assertIn("Quick Search", self.body, "Quick Search Mode not documented")

    def test_interactive_refinement(self) -> None:
        has_header = "Interactive Refinement" in self.body
        has_word = "refinement" in self.body.lower()
        msg = "Interactive Refinement section not documented"
        self.assertTrue(has_header or has_word, msg)

    def test_output_formats_step_7_5(self) -> None:
        step_75_found = "Step 7.5" in self.body or "Output Formats" in self.body
        self.assertTrue(step_75_found, "Step 7.5 / Output Formats section missing")
        formats = ["JSON", "Markdown", "SARIF"]
        found_formats = [f for f in formats if f in self.body]
        msg = f"Expected >= 2 of {formats} in body, found: {found_formats}"
        self.assertGreaterEqual(len(found_formats), 2, msg)

    def test_sarif_mentioned(self) -> None:
        self.assertIn("SARIF", self.body, "SARIF output format not mentioned")

    def test_skill_composition_reference(self) -> None:
        lower = self.body.lower()
        has_composition = (
            "orchestrator" in lower
            or "orchestrat" in lower
            or "composition" in lower
            or "delegate" in lower
        )
        msg = "Skill composition / orchestrator principle not mentioned"
        self.assertTrue(has_composition, msg)

    def test_agent_surgery_family_skills(self) -> None:
        family_skills = [
            "surgical-orchestration",
            "surgical-implementation",
            "surgical-hermesdothealth",
        ]
        found = [s for s in family_skills if s in self.body]
        msg = f"Expected >= 1 of {family_skills} referenced in body"
        self.assertGreaterEqual(len(found), 1, msg)

    def test_source_credibility_tiers(self) -> None:
        lower = self.body.lower()
        has_credibility = "credibility" in lower or "tier" in lower or "weight" in lower
        msg = "Source credibility / tier scoring not mentioned"
        self.assertTrue(has_credibility, msg)

    def test_plan_first_step_8c_and_pitfalls(self) -> None:
        body_lower = self.body.lower()
        markers = (
            "plan-first",
            "step 8c",
            "proportionality",
            "identity check",
            "dual-agent",
            "investigation pitfalls",
        )
        for marker in markers:
            self.assertIn(marker, body_lower, f"Missing Nov-5/v1.5 marker: {marker}")

    def test_portable_related_skills_and_refs_budget(self) -> None:
        hermes = self.fm.get("metadata", {}).get("hermes", {})
        related = hermes.get("related_skills", [])
        self.assertIsInstance(related, list)
        self.assertGreaterEqual(len(related), 5)
        for skill in related:
            msg = f"Non-portable id: {skill!r}"
            self.assertRegex(str(skill), r"^[a-z0-9-]+$", msg)
        ref_scope = REFERENCES_DIR / "investigation-scope-and-subagents.md"
        msg = "Missing references/investigation-scope-and-subagents.md"
        self.assertTrue(ref_scope.is_file(), msg)


class TestBestYouCanDoProtocol(unittest.TestCase):
    """Validate 'Best You Can Do' escalation principles and ref integrity."""

    content: str
    fm: dict[str, Any]
    body: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.content = SKILL_PATH.read_text(encoding="utf-8")
        cls.fm, cls.body = _parse_frontmatter(cls.content)

    def test_escalation_protocol_section_present(self) -> None:
        self.assertIn("Best You Can Do", self.body)
        self.assertIn("Escalation Protocol", self.body)

    def test_subagent_depth_pillar(self) -> None:
        has_depth = "Subagent Depth" in self.body or "parallel retrievals" in self.body
        self.assertTrue(has_depth)

    def test_multi_format_output_pillar(self) -> None:
        has_header = "Multi-Format Output" in self.body
        has_phrase = "all 4 output formats" in self.body
        self.assertTrue(has_header or has_phrase)

    def test_external_verification_pillar(self) -> None:
        self.assertTrue("External Verification" in self.body or "Tier 1" in self.body)

    def test_actionable_recommendations_pillar(self) -> None:
        has_recs = "Concrete Endpoints" in self.body or "concrete endpoint" in self.body
        self.assertTrue(has_recs)

    def test_all_reference_files_exist_on_disk(self) -> None:
        refs = re.findall(r"references/([a-z0-9-]+\.md)", self.body)
        self.assertTrue(len(refs) > 0, "No references found in SKILL.md")
        for ref in set(refs):
            ref_path = REFERENCES_DIR / ref
            msg = f"Missing referenced file: references/{ref}"
            self.assertTrue(ref_path.exists(), msg)

    def test_no_stale_telegram_bot_auth_reference(self) -> None:
        self.assertNotIn("`references/telegram-bot-auth.md`", self.body)


class TestReportSchemaContract(unittest.TestCase):
    """JSON report machine contract: structure is validated, not assumed."""

    schema_path: pathlib.Path
    example_path: pathlib.Path

    @classmethod
    def setUpClass(cls) -> None:
        cls.schema_path = TEMPLATES_DIR / "report.schema.json"
        fixtures_dir = pathlib.Path(__file__).resolve().parent.parent / "fixtures"
        cls.example_path = fixtures_dir / "report.example.json"

    def test_schema_file_exists(self) -> None:
        msg = "templates/report.schema.json missing"
        self.assertTrue(self.schema_path.exists(), msg)

    def test_schema_is_json_schema_2020_12(self) -> None:
        schema = json.loads(self.schema_path.read_text(encoding="utf-8"))
        expected_schema = "https://json-schema.org/draft/2020-12/schema"
        self.assertEqual(schema.get("$schema"), expected_schema)
        self.assertIn("required", schema)

    def test_example_and_docs_reports_validate_against_schema(self) -> None:
        schema = json.loads(self.schema_path.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        validator = jsonschema.Draft202012Validator(schema)

        paths = (
            JSON_TEMPLATE_PATH,
            self.example_path,
            DOCS_DIR / "surgical-investigation-report.json",
        )
        for path in paths:
            self.assertTrue(path.is_file(), f"Missing JSON report: {path}")
            doc = json.loads(path.read_text(encoding="utf-8"))
            validator.validate(doc)

    def test_schema_accepts_extended_fields_and_rejects_bad_agent_type(self) -> None:
        schema = json.loads(self.schema_path.read_text(encoding="utf-8"))
        validator = jsonschema.Draft202012Validator(schema)
        valid_doc = json.loads(self.example_path.read_text(encoding="utf-8"))
        a11y_item = {"status": "good", "finding": "WCAG OK", "source": "WCAG 2.2"}
        otel_item = {"status": "warn", "finding": "Trace gap", "source": "OTel"}
        valid_doc["practices"]["accessibility"] = [a11y_item]
        valid_doc["practices"]["observability"] = [otel_item]
        valid_doc["sbom"] = {"format": "CycloneDX", "componentCount": 12}
        cvss_prefix = "CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/"
        cvss_vec = f"{cvss_prefix}VC:H/VI:N/VA:N/SC:N/SI:N/SA:N"
        valid_doc["dependencies"].append(
            {
                "name": "demo",
                "version": "1.0.0",
                "latest": "1.0.1",
                "status": "bad",
                "tier": 1,
                "cve": "CVE-2026-0001",
                "cvss_v4_vector": cvss_vec,
                "epss": 0.42,
                "kev": True,
                "reachable": True,
            }
        )
        validator.validate(valid_doc)

        bad_doc = json.loads(self.example_path.read_text(encoding="utf-8"))
        bad_agent = {"file": "CLAUDE.md", "type": "nonexistent-type", "summary": "x"}
        bad_doc["agentFiles"] = [bad_agent]
        with self.assertRaises(jsonschema.ValidationError):
            validator.validate(bad_doc)

        bad_cvss = json.loads(self.example_path.read_text(encoding="utf-8"))
        bad_cvss["dependencies"][0]["cvss_v4_vector"] = "CVSS:3.1/AV:N"
        with self.assertRaises(jsonschema.ValidationError):
            validator.validate(bad_cvss)

    def test_sarif_report_uses_1_5_0_and_file_uris(self) -> None:
        fm, _ = _parse_frontmatter(SKILL_PATH.read_text(encoding="utf-8"))
        expected_version = str(fm["version"])
        sarif_paths = (
            SARIF_TEMPLATE_PATH,
            DOCS_DIR / "surgical-investigation-report.sarif",
        )
        for sarif_path in sarif_paths:
            sarif = json.loads(sarif_path.read_text(encoding="utf-8"))
            self.assertEqual(sarif.get("version"), "2.1.0")
            run = sarif["runs"][0]
            self.assertEqual(run["tool"]["driver"]["version"], expected_version)
            for result in run.get("results", []):
                for loc in result.get("locations", []):
                    uri = loc["physicalLocation"]["artifactLocation"]["uri"]
                    self.assertFalse(uri.endswith("/"), f"Dir URI: {uri}")

    def test_template_carries_every_required_top_level_key(self) -> None:
        schema = json.loads(self.schema_path.read_text(encoding="utf-8"))
        template = json.loads(JSON_TEMPLATE_PATH.read_text(encoding="utf-8"))
        for key in schema["required"]:
            self.assertIn(key, template, f"report.json missing key {key!r}")

    def test_example_cites_a_tier_for_every_external_finding(self) -> None:
        doc = json.loads(self.example_path.read_text(encoding="utf-8"))
        for item in doc["externalResearch"]:
            self.assertIn("tier", item)
            self.assertIn(item["tier"], (1, 2, 3, 4, 5))


class TestReportHtmlWCAGAndMermaid(unittest.TestCase):
    """Verify Mermaid v11 + ELK, WCAG 2.2 accessibility, and diagram hygiene."""

    def test_html_reports_have_mermaid_v11_elk_and_wcag_rules(self) -> None:
        required_tokens = (
            "mermaid@11",
            "@mermaid-js/layout-elk",
            "registerLayoutLoaders",
            "layout: 'elk'",
            "scroll-margin-top: 76px",
            "min-width: 44px",
            "min-height: 44px",
            ":focus-visible",
            'role="dialog"',
            'aria-modal="true"',
            'for="followup-input"',
            "background-color: #0d419d",
            "background-color: #b5b836",
            ".badge-good",
            ".badge-warn",
            ".badge-bad",
            "prefers-color-scheme: light",
            "prefers-reduced-motion: reduce",
            "prefers-contrast: more",
            "forced-colors: active",
            "-webkit-text-fill-color: currentColor",
            "Accessibility (WCAG 2.2)",
            "Observability",
        )
        docs_html = DOCS_DIR / "surgical-investigation-report.html"
        for html_path in (HTML_TEMPLATE_PATH, docs_html):
            self.assertTrue(html_path.is_file(), f"Missing HTML report: {html_path}")
            html = html_path.read_text(encoding="utf-8")
            for token in required_tokens:
                self.assertIn(token, html, f"{html_path.name} missing: {token}")

    def test_mermaid_sources_accessible_and_modern(self) -> None:
        mmd_files = sorted(DOCS_DIR.glob("*.mmd"))
        msg = "Expected at least 4 .mmd diagrams in docs/"
        self.assertGreaterEqual(len(mmd_files), 4, msg)
        for mmd_path in mmd_files:
            content = mmd_path.read_text(encoding="utf-8")
            self.assertIn("accTitle:", content, f"{mmd_path.name} missing accTitle:")
            self.assertIn("accDescr:", content, f"{mmd_path.name} missing accDescr:")
            self.assertNotIn("code-review-and-quality", content)
            self.assertNotIn("Superpowers", content)
        backend_path = DOCS_DIR / "backend-architecture.mmd"
        backend_mmd = backend_path.read_text(encoding="utf-8")
        is_arch_beta = backend_mmd.lstrip().startswith("architecture-beta")
        self.assertTrue(is_arch_beta, "backend-architecture.mmd must be arch-beta")

    def test_reference_mermaid_blocks_declare_accessibility(self) -> None:
        checked = 0
        for ref_path in sorted(REFERENCES_DIR.glob("*.md")):
            text = ref_path.read_text(encoding="utf-8")
            for match in re.finditer(r"```mermaid\n(.*?)```", text, re.S):
                block = match.group(1)
                self.assertIn("accTitle:", block, f"{ref_path.name} missing accTitle:")
                self.assertIn("accDescr:", block, f"{ref_path.name} missing accDescr:")
                checked += 1
        self.assertGreater(checked, 0, "Expected mermaid examples in references/")

    def test_html_reports_have_no_raw_markdown_backticks(self) -> None:
        html = (DOCS_DIR / "surgical-investigation-report.html").read_text(
            encoding="utf-8"
        )
        match = re.search(r"<main[^>]*>(.*?)</main>", html, re.S)
        assert match is not None, "Missing <main> element in docs HTML report"
        self.assertNotIn("`", match.group(1))


if __name__ == "__main__":
    # Allow running directly: python test_surgical_investigation_skill.py
    unittest.main(verbosity=2)
