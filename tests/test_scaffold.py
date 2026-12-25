"""End-to-end test: scaffold a project, then build, test and package it like a user would."""

import importlib.util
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

        result = py("build.py", "build", SYSTEM, cwd=self.dest)
        self.assertIn("LICENSE", result.stdout + result.stderr)
        output = self.dest / "dist" / SYSTEM
        self.assertEqual([p.name for p in output.iterdir()], ["test-game"], "no package without a LICENSE")
        (output / "test-game-0.0.9-old.zip").write_text("old", encoding="utf-8")
        (self.dest / "LICENSE").write_text("test\n", encoding="utf-8")
        result = py("build.py", "build", SYSTEM, cwd=self.dest)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        folder, package = sorted(output.iterdir())  # the older package is gone
        self.assertEqual(folder.name, "test-game")
        self.assertRegex(package.name, rf"^test-game-0\.1\.0-{SYSTEM}-\w+\.(zip|tar\.gz)$")
        unpacked = self.dest / "work" / "unpacked"
        shutil.unpack_archive(package, unpacked)
        self.assertEqual([p.name for p in unpacked.iterdir()], ["test-game"])
        self.assertTrue((unpacked / "test-game" / "LICENSE").is_file())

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


class LiteBuildTests(unittest.TestCase):
    LITE = ROOT / "skills" / "v-recomp" / "assets" / "optional" / "build-lite" / "build.py"

    def test_menu_and_errors(self) -> None:
        menu = subprocess.run([sys.executable, str(self.LITE)], input="99\nq\n", capture_output=True, text=True)
        self.assertEqual(menu.returncode, 0, menu.stderr)
        self.assertIn("build.py chain check-all", menu.stdout)
        self.assertEqual(py(self.LITE, "check").returncode, 2, "a category alone does nothing")
        self.assertEqual(py(self.LITE, "check", "nope").returncode, 1)

    def test_chain_stops_and_its_steps_exist(self) -> None:
        spec = importlib.util.spec_from_file_location("lite", self.LITE)
        lite = sys.modules["lite"] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(lite)
        names = {f"{category} {c.name}" for category, commands in lite.COMMANDS.items() for c in commands}
        for command in lite.COMMANDS["chain"]:
            self.assertLessEqual(set(command.chain), names)
        done = []
        steps = [lite.Command("a", "", lambda _: done.append("a") or 0), lite.Command("b", "", lite.script("git nope")),
                 lite.Command("c", "", lambda _: done.append("c") or 0)]
        lite.COMMANDS = {"check": steps, "chain": [lite.Command("all", "", chain=("check a", "check b", "check c"))]}
        self.assertNotEqual(lite.main(["chain", "all"]), 0)
        self.assertEqual(done, ["a"])


class WebStorageGuardTests(unittest.TestCase):
    GUARD = ROOT / "skills" / "v-recomp" / "assets" / "optional" / "tests" / "test_web_storage.py"

    def test_guard_accepts_our_names_and_refuses_others(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            guard, page = Path(tmp) / "tests" / "test_web_storage.py", Path(tmp) / "web" / "app.js"
            guard.parent.mkdir()
            page.parent.mkdir()
            guard.write_text(self.GUARD.read_text(encoding="utf-8").replace('"my-game"', '"test-game"'), encoding="utf-8")
            for code, passes in (('const KEY = "test-game-volume"; localStorage.setItem(KEY, 1)', True),
                                 ('localStorage.setItem("volume", 1)', False), ("no storage at all", False)):
                page.write_text(code, encoding="utf-8")
                result = py(guard, cwd=Path(tmp))
                self.assertEqual(result.returncode == 0, passes, code + result.stderr)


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
