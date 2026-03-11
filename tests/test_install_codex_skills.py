from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
INSTALLER = REPO_ROOT / "scripts" / "install_codex_skills.py"


class InstallCodexSkillsTests(unittest.TestCase):
    def test_list_skills(self) -> None:
        result = subprocess.run(
            ["python3", str(INSTALLER), "--list"],
            cwd=REPO_ROOT,
            check=True,
            capture_output=True,
            text=True,
        )

        skills = result.stdout.splitlines()
        self.assertIn("init-reel-project", skills)
        self.assertIn("run-reel-project", skills)

    def test_install_into_temp_target(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            target = Path(temp_dir) / "skills"
            subprocess.run(
                ["python3", str(INSTALLER), "--target", str(target)],
                cwd=REPO_ROOT,
                check=True,
                capture_output=True,
                text=True,
            )

            self.assertTrue((target / "init-reel-project" / "SKILL.md").exists())
            self.assertTrue((target / "run-reel-project" / "SKILL.md").exists())


if __name__ == "__main__":
    unittest.main()
