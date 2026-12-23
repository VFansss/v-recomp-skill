#!/usr/bin/env python3
"""One menu for every command of this project (Python 3 stdlib only).

  build.py                       menu
  build.py <category> <command>  run one command, for example: build.py run dev

This is the small version from the v-recomp skill. The full one uses the same table, so when the
project grows (native builds, packages, releases) the entries below can be moved into it.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent
NAME = "my-project"


class ToolError(RuntimeError):
    """Something is missing or failed; the message says what to do."""


def script(line: str) -> Callable[[object], int]:
    """A command that runs one program, for example script("npm run build")."""
    def func(_args: object) -> int:
        program, *rest = line.split()
        found = shutil.which(program)  # on Windows npm is npm.cmd, which needs its full path
        if not found:
            raise ToolError(f"'{program}' not found: install it and open a new terminal")
        print(f"[build.py] {line}", flush=True)
        return subprocess.run([found, *rest], cwd=ROOT).returncode
    return func


@dataclass(frozen=True)
class Command:
    name: str
    label: str
    func: Callable[[object], int] | None = None
    chain: tuple[str, ...] = ()  # existing commands, run in order until one fails; used instead of func


COMMANDS: dict[str, list[Command]] = {
    "build": [
        Command("web", "Build - Web", script("npm run build")),
    ],
    "run": [
        Command("web", "Run - Web", script("npm run preview")),
        Command("dev", "Run - Web dev", script("npm run dev")),
        # For Tailscale names, Vite also needs server.allowedHosts: ['.ts.net'] in its config.
        Command("dev-lan", "Run - Web dev + network", script("npm run dev -- --host")),
    ],
    "install": [
        Command("deps", "Install - Dependencies", script("npm ci")),
    ],
    "check": [
        Command("types", "Check - Types", script("npm run check")),
        Command("tests", "Check - Tests", script("npm test")),
    ],
    "project": [],
    "chain": [
        Command("build-run-web", "Run fresh web build", chain=("build web", "run web")),
        Command("check-all", "All checks", chain=("check types", "check tests")),
    ],
}


def execute(category: str, name: str) -> int:
    command = next((c for c in COMMANDS.get(category, []) if c.name == name), None)
    if command is None:
        raise ToolError(f"no command '{category} {name}': run build.py without arguments to see them all")
    if command.func:
        return command.func(None)
    for step in command.chain:
        code = execute(*step.split())
        if code != 0:
            print(f"[build.py] Stopped at '{step}'.", file=sys.stderr)
            return code
    return 0


def show(only: str = "") -> dict[str, tuple[str, str]]:
    """Print the commands; return number -> (category, name)."""
    numbers = {}
    for digit, (category, commands) in enumerate(COMMANDS.items(), 1):
        if not commands or only not in ("", category):
            continue
        print(f"\n  {category.upper()}")
        for position, c in enumerate(commands, 1):
            numbers[f"{digit}{position}"] = (category, c.name)
            text = f"{c.label:<24} {' > '.join(c.chain)}"
            print(f"  {digit}{position}  {text:<50} build.py {category} {c.name}")
    return numbers


def main(argv: list[str]) -> int:
    try:
        if len(argv) == 2:
            return execute(*argv)
        if argv:
            show(argv[0] if argv[0] in COMMANDS else "")
            return 2  # nothing was done
        while True:
            print(f"\n=== {NAME} ===")
            numbers = show()
            choice = input("\n   q  Quit\n> ").strip().lower()
            if choice in ("", "q"):
                return 0
            if choice in numbers:
                try:
                    execute(*numbers[choice])
                except ToolError as exc:
                    print(f"[build.py] {exc}", file=sys.stderr)
    except ToolError as exc:
        print(f"[build.py] {exc}", file=sys.stderr)
        return 1
    except (EOFError, KeyboardInterrupt):
        return 130


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
