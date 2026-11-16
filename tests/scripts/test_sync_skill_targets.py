"""Tests for scripts/sync-skill.sh — discovery, 8 targets, dedupe, sync, verify.

All tests are hermetic inside temporary HOME and temporary git checkouts.
"""

from __future__ import annotations

import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

REPO = pathlib.Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "sync-skill.sh"
SKILL_NAME = "surgical-investigation"
ALL_EIGHT_REL = (
    f".hermes/skills/{SKILL_NAME}",
    f".config/opencode/skills/{SKILL_NAME}",
    f".gemini/antigravity-cli/skills/{SKILL_NAME}",
    f".gemini/skills/{SKILL_NAME}",
    f".gemini/surgical/{SKILL_NAME}",
    f".cursor/skills/{SKILL_NAME}",
    f".copilot/skills/{SKILL_NAME}",
    f".agents/skills/{SKILL_NAME}",
)


def run_script(
    mode: str | None, home: pathlib.Path, script: pathlib.Path = SCRIPT
) -> subprocess.CompletedProcess[str]:
    """Run sync-skill.sh with isolated HOME and clean SKILL_TARGETS."""
    env = dict(os.environ)
    env["HOME"] = str(home)
    env.pop("SKILL_TARGETS", None)
    cmd = ["bash", str(script)]
    if mode is not None:
        cmd.append(mode)
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        env=env,
        cwd=str(script.parent.parent),
    )


class SyncScriptTestBase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="sync-skill-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home = self.tmp / "home"
        self.home.mkdir()

    def make_install(self, rel: str) -> pathlib.Path:
        d = self.home / rel
        d.mkdir(parents=True, exist_ok=True)
        (d / "SKILL.md").write_text(f"---\nname: {SKILL_NAME}\n---\n", encoding="utf-8")
        return d

    def make_checkout(
        self, dirname: str = "checkout", *, full: bool = False
    ) -> pathlib.Path:
        repo = self.tmp / dirname
        (repo / "scripts").mkdir(parents=True)
        shutil.copy2(REPO / "SKILL.md", repo / "SKILL.md")
        shutil.copy2(SCRIPT, repo / "scripts" / SCRIPT.name)
        (repo / "scripts" / SCRIPT.name).chmod(0o755)
        if full:
            for name in ("README.md", "LICENSE", "AGENTS.md"):
                shutil.copy2(REPO / name, repo / name)
            shutil.copytree(REPO / "references", repo / "references")
            shutil.copytree(REPO / "templates", repo / "templates")
            (repo / "docs").mkdir()
            (repo / "docs" / "report.html").write_text("repo-only-doc\n")
            (repo / "tests").mkdir()
            (repo / "tests" / "test_x.py").write_text("assert True\n")
            (repo / ".github").mkdir()
            (repo / ".github" / "ci.yml").write_text("name: ci\n")
            (repo / "node_modules" / "pkg").mkdir(parents=True)
            (repo / "node_modules" / "pkg" / "index.js").write_text("x\n")
            (repo / "scripts" / "conform.py").write_text("# repo-only\n")
            (repo / "scripts" / "run-ci-locally.py").write_text("# repo-only\n")
        subprocess.run(
            ["git", "init", "-q"],
            cwd=repo,
            check=True,
            capture_output=True,
        )
        return repo

    def targets_in(self, out: str) -> list[str]:
        found = []
        for raw_line in out.splitlines():
            line = raw_line.strip()
            for tag in ("[OK  ]", "[SKIP]", "[NEW ]", "[STALE]", "[FAIL]", "[DEDUPE]"):
                if line.startswith(tag):
                    rest = line[len(tag) :].strip()
                    found.append(rest.split(" — ")[0].split(" ")[0])
                    break
        return found


class TestTargetDiscovery(SyncScriptTestBase):
    def test_discovers_nested_hermes_install(self) -> None:
        self.make_install(f".hermes/skills/DOCTOR/{SKILL_NAME}")
        r = run_script("list", self.home)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f".hermes/skills/DOCTOR/{SKILL_NAME}", r.stdout)
        self.assertNotIn(
            f"[SKIP] .hermes/skills/{SKILL_NAME}",
            r.stdout,
            "flat path must not be probed when a nested install exists",
        )

    def test_discovers_flat_hermes_install(self) -> None:
        self.make_install(f".hermes/skills/{SKILL_NAME}")
        r = run_script("list", self.home)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f".hermes/skills/{SKILL_NAME}", r.stdout)

    def test_discovers_both_layouts_when_both_exist(self) -> None:
        self.make_install(f".hermes/skills/{SKILL_NAME}")
        self.make_install(f".hermes/skills/DOCTOR/{SKILL_NAME}")
        r = run_script("list", self.home)
        targets = self.targets_in(r.stdout)
        self.assertIn(f".hermes/skills/{SKILL_NAME}", targets)
        self.assertIn(f".hermes/skills/DOCTOR/{SKILL_NAME}", targets)

    def test_falls_back_to_flat_path_when_nothing_installed(self) -> None:
        r = run_script("list", self.home)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"[SKIP] .hermes/skills/{SKILL_NAME}", r.stdout)

    def test_lists_all_eight_agent_roots(self) -> None:
        r = run_script("list", self.home)
        self.assertEqual(r.returncode, 0, r.stderr)
        for rel in ALL_EIGHT_REL:
            self.assertIn(rel, r.stdout)

    def test_skill_name_comes_from_frontmatter_not_directory_name(self) -> None:
        repo = self.make_checkout(dirname="surgical-inv-src")
        self.make_install(f".hermes/skills/DOCTOR/{SKILL_NAME}")
        r = run_script("list", self.home, script=repo / "scripts" / SCRIPT.name)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"skill  : {SKILL_NAME}", r.stdout)
        self.assertIn(f".hermes/skills/DOCTOR/{SKILL_NAME}", r.stdout)

    def test_dedupes_leaf_and_parent_symlinks(self) -> None:
        primary = self.make_install(f".hermes/skills/{SKILL_NAME}")
        opencode_skills = self.home / ".config" / "opencode" / "skills"
        opencode_skills.mkdir(parents=True)
        (opencode_skills / SKILL_NAME).symlink_to(primary)
        (self.home / ".cursor").mkdir(parents=True)
        (self.home / ".cursor" / "skills").symlink_to(self.home / ".hermes" / "skills")
        r = run_script("list", self.home)
        self.assertEqual(r.returncode, 0, r.stderr)
        combined = r.stdout + r.stderr
        self.assertIn(f"[DEDUPE] .config/opencode/skills/{SKILL_NAME}", combined)
        self.assertIn(f"[DEDUPE] .cursor/skills/{SKILL_NAME}", combined)


class TestSyncAndVerifyBehavior(SyncScriptTestBase):
    def test_default_mode_is_check_and_exits_nonzero_on_missing(self) -> None:
        repo = self.make_checkout(full=True)
        r = run_script(None, self.home, script=repo / "scripts" / SCRIPT.name)
        self.assertEqual(r.returncode, 1, f"stdout={r.stdout}\nstderr={r.stderr}")

    def test_sync_mirrors_runtime_prunes_orphans_and_preserves_archive(self) -> None:
        repo = self.make_checkout(full=True)
        hermes_dir = self.home / ".hermes" / "skills" / SKILL_NAME
        (hermes_dir / "docs" / "_archive-2026-09-21").mkdir(parents=True)
        (hermes_dir / "docs" / "old.html").write_text("stale\n")
        archive_file = hermes_dir / "docs" / "_archive-2026-09-21" / "README.md"
        archive_file.write_text("keep me\n")
        (hermes_dir / "scripts").mkdir(parents=True)
        (hermes_dir / "scripts" / "sync-skill.sh").write_text("orphan\n")
        (hermes_dir / "node_modules" / "x").mkdir(parents=True)
        (hermes_dir / "node_modules" / "x" / "y.js").write_text("orphan\n")

        res_sync = run_script("sync", self.home, script=repo / "scripts" / SCRIPT.name)
        self.assertEqual(res_sync.returncode, 0, res_sync.stdout + res_sync.stderr)
        res_verify = run_script(
            "verify", self.home, script=repo / "scripts" / SCRIPT.name
        )
        self.assertEqual(
            res_verify.returncode, 0, res_verify.stdout + res_verify.stderr
        )

        for rel in ALL_EIGHT_REL:
            target = self.home / rel
            self.assertTrue((target / "SKILL.md").is_file())
            self.assertTrue((target / "AGENTS.md").is_file())
            self.assertTrue((target / "LICENSE").is_file())
            self.assertTrue((target / "templates" / "report.html").is_file())
            self.assertFalse((target / "tests").exists())
            self.assertFalse((target / ".github").exists())
            self.assertFalse((target / "scripts").exists())
            self.assertFalse((target / "node_modules").exists())
            if target != hermes_dir:
                self.assertFalse((target / "docs").exists())

        self.assertTrue(archive_file.is_file())
        self.assertEqual(archive_file.read_text(), "keep me\n")
        self.assertFalse((hermes_dir / "docs" / "old.html").exists())

        # Verify catches drift
        (hermes_dir / "SKILL.md").write_text("drifted\n")
        res_drift = run_script(
            "verify", self.home, script=repo / "scripts" / SCRIPT.name
        )
        self.assertEqual(res_drift.returncode, 1)

    def test_include_scripts_opt_in_still_excludes_repo_tools(self) -> None:
        repo = self.make_checkout(full=True)
        (repo / ".sync-include-scripts").write_text("scripts\n")
        (repo / "scripts" / "runtime_helper.py").write_text("HELPER = 1\n")

        res = run_script("sync", self.home, script=repo / "scripts" / SCRIPT.name)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        target = self.home / ".hermes" / "skills" / SKILL_NAME
        self.assertTrue((target / "scripts" / "runtime_helper.py").is_file())
        self.assertFalse((target / "scripts" / "conform.py").exists())
        self.assertFalse((target / "scripts" / "sync-skill.sh").exists())
        self.assertFalse((target / "scripts" / "run-ci-locally.py").exists())


class TestCheckoutGuard(SyncScriptTestBase):
    def test_refuses_to_run_outside_a_checkout(self) -> None:
        stray = self.tmp / "stray" / "scripts"
        stray.mkdir(parents=True)
        shutil.copy2(SCRIPT, stray / SCRIPT.name)
        (stray / SCRIPT.name).chmod(0o755)
        r = run_script("list", self.home, script=stray / SCRIPT.name)
        self.assertEqual(r.returncode, 2, f"stdout={r.stdout} stderr={r.stderr}")
        self.assertIn("not a git checkout", r.stderr)

    def test_reports_its_own_commit_from_inside_a_checkout(self) -> None:
        repo = self.make_checkout()
        r = run_script("list", self.home, script=repo / "scripts" / SCRIPT.name)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("not a git repo", r.stdout)
        self.assertIn("commit :", r.stdout)


class TestScriptSurface(SyncScriptTestBase):
    def test_help_lists_every_mode(self) -> None:
        r = run_script("--help", self.home)
        self.assertEqual(r.returncode, 0, r.stderr)
        for mode in ("check", "sync", "verify", "list"):
            self.assertIn(mode, r.stdout)

    def test_bash_syntax_is_valid(self) -> None:
        r = subprocess.run(["bash", "-n", str(SCRIPT)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_script_is_executable(self) -> None:
        self.assertTrue(
            os.access(SCRIPT, os.X_OK), "scripts/sync-skill.sh must be executable"
        )

    def test_unknown_mode_exits_2(self) -> None:
        r = run_script("frobnicate", self.home)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
