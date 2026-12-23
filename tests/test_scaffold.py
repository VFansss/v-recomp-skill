"""End-to-end test: scaffold a project, then build, test and package it like a user would."""

import platform
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SYSTEM = {"Windows": "windows", "Darwin": "macos"}.get(platform.system(), "linux")
SCAFFOLD = ROOT / "skills" / "v-recomp" / "scripts" / "scaffold.py"


def py(*args: object, cwd: Path = ROOT) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *map(str, args)], cwd=cwd, capture_output=True, text=True)


class ScaffoldTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.dest = Path(tmp.name) / "test-game"

    def scaffold(self, *extra: str) -> subprocess.CompletedProcess:
        return py(SCAFFOLD, "--name", "test-game", "--title", "Test Game: Forever", "--dest", self.dest, *extra)

    def test_generated_project_works(self) -> None:
        self.assertEqual(self.scaffold().returncode, 0)
        for path in self.dest.rglob("*"):
            if path.is_file():
                self.assertNotIn("@@", path.read_text(encoding="utf-8"), path)
        subprocess.run(["git", "init", "-q"], cwd=self.dest, check=True)

        result = py("build.py", "chain", "check-all", cwd=self.dest)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

        self.assertEqual(py("build.py", "build", f"{SYSTEM}-package", cwd=self.dest).returncode, 1, "must refuse without LICENSE")
        (self.dest / "LICENSE").write_text("test\n", encoding="utf-8")
        result = py("build.py", "build", f"{SYSTEM}-package", cwd=self.dest)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(len(list((self.dest / "dist").glob("test-game-0.1.0-*.zip"))), 1)

        self.assertEqual(py("build.py", "run", SYSTEM, cwd=self.dest).returncode, 0)

        workflows = self.dest / ".github" / "workflows"  # the optional one must match the same commands
        shutil.copy(ROOT / "skills" / "v-recomp" / "assets" / "optional" / "workflows" / "release.yml", workflows)
        result = py("build.py", "check", "python", cwd=self.dest)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

        (self.dest / "game.dat.iso").write_bytes(b"x")  # *.iso is gitignored, so force it in
        subprocess.run(["git", "add", "-f", "game.dat.iso"], cwd=self.dest, check=True)
        self.assertEqual(py("build.py", "check", "legal", cwd=self.dest).returncode, 1)

    def test_existing_files_are_never_overwritten(self) -> None:
        self.dest.mkdir()
        readme = self.dest / "README.md"
        readme.write_text("mine", encoding="utf-8")
        self.assertEqual(self.scaffold().returncode, 1)
        self.assertEqual([p.name for p in self.dest.iterdir()], ["README.md"])
        self.assertEqual(self.scaffold("--skip-existing").returncode, 0)
        self.assertEqual(readme.read_text(encoding="utf-8"), "mine")
        self.assertTrue((self.dest / "build.py").is_file())


class SkillFileTests(unittest.TestCase):
    def test_names_match_their_folders(self) -> None:
        """Agents find a skill or command by its folder, and refuse it when the name differs."""
        files = sorted((ROOT / "skills").rglob("SKILL.md"))
        self.assertEqual([f.parent.name for f in files], ["v-braindump", "v-recomp-learn", "v-recomp"])
        for f in files:
            lines = f.read_text(encoding="utf-8").splitlines()
            self.assertEqual(lines[:2], ["---", f"name: {f.parent.name}"], f)
            self.assertRegex(lines[2], r"^description: .{40,1024}$", f)


if __name__ == "__main__":
    unittest.main()
