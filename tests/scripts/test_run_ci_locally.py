"""Behavioral tests for scripts/run-ci-locally.py."""

from __future__ import annotations

import importlib.util
import os
import pathlib
import shutil
import stat
import tempfile
import unittest
from types import ModuleType
from unittest import mock

REPO = pathlib.Path(__file__).resolve().parents[2]
SCRIPT_PATH = REPO / "scripts" / "run-ci-locally.py"


def _load_run_ci() -> ModuleType:
    spec = importlib.util.spec_from_file_location("run_ci_locally", SCRIPT_PATH)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _make_executable(path: pathlib.Path, body: str) -> None:
    path.write_text(body, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


class TestRunCiLocally(unittest.TestCase):
    """Verify tool discovery, PATH augmentation, and step handling."""

    mod: ModuleType

    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = _load_run_ci()

    def setUp(self) -> None:
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="run-ci-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def test_augmented_path_prepends_local_bin_when_missing(self) -> None:
        fake_home = self.tmp / "home"
        local_bin = fake_home / ".local" / "bin"
        local_bin.mkdir(parents=True)
        for tool in self.mod.LOCAL_CLI_TOOLS:
            _make_executable(local_bin / tool, "#!/usr/bin/env bash\nexit 0\n")
        stub_python = local_bin / "python3"
        _make_executable(stub_python, "#!/usr/bin/env bash\nexit 0\n")

        minimal_path = "/usr/local/bin:/usr/bin:/bin"
        with (
            mock.patch.dict(
                os.environ, {"HOME": str(fake_home), "PATH": minimal_path}, clear=False
            ),
            mock.patch("importlib.util.find_spec", return_value=None),
        ):
            found_python = self.mod._pytest_python()
            ready = self.mod._tool_environment_ready()

        self.assertEqual(found_python, stub_python.resolve())
        self.assertTrue(ready)

    def test_run_step_skips_package_install_when_tools_ready(self) -> None:
        self.assertTrue(
            self.mod._run_step(
                1,
                {"name": "Checkout", "uses": "actions/checkout@v4"},
                tools_ready=False,
            )
        )
        self.assertTrue(
            self.mod._run_step(
                2,
                {"name": "Install deps", "run": "python3 -m pip install pytest"},
                tools_ready=True,
            )
        )

    def test_run_step_reports_failure_for_nonzero_exit(self) -> None:
        self.assertFalse(
            self.mod._run_step(
                3,
                {"name": "Failing check", "run": "echo boom >&2; exit 1"},
                tools_ready=True,
            )
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
