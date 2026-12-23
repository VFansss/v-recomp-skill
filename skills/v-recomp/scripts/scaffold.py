#!/usr/bin/env python3
"""Create the skeleton of a new recomp project from assets/project (stdlib only).

  py scaffold.py --name my-game --title "My Game Forever" --dest ../my-game

Existing files are never overwritten: the script stops and lists them. Pass --skip-existing to add
only what is missing, for example when bringing an older project in line. --dry-run writes nothing.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parent.parent / "assets" / "project"


def target_path(template: Path) -> Path:
    """dot_github/workflows/ci.yml.tmpl -> .github/workflows/ci.yml"""
    parts = ["." + p[4:] if p.startswith("dot_") else p for p in template.relative_to(TEMPLATES).parts]
    return Path(*parts).with_name(parts[-1].removesuffix(".tmpl"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--name", required=True, help="repository and binary name: lowercase letters, digits, hyphens")
    parser.add_argument("--title", required=True, help="human-readable project title")
    parser.add_argument("--dest", required=True, type=Path)
    parser.add_argument("--skip-existing", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    if not re.fullmatch(r"[a-z][a-z0-9]*(-[a-z0-9]+)*", args.name):
        parser.error("--name must look like 'my-game' and start with a letter")
    if re.search(r'["\\\r\n]', args.title):
        parser.error("--title cannot contain double quotes, backslashes or line breaks")

    ident = args.name.replace("-", "_")
    values = {"@@NAME@@": args.name, "@@TITLE@@": args.title, "@@IDENT@@": ident, "@@PREFIX@@": ident.upper()}
    plan = {target_path(t): t for t in sorted(TEMPLATES.rglob("*.tmpl"))}
    existing = [p for p in plan if (args.dest / p).exists()]
    if existing and not args.skip_existing:
        print("Nothing written. These files already exist:", file=sys.stderr)
        for path in existing:
            print(f"  {path.as_posix()}", file=sys.stderr)
        return 1

    for path, template in plan.items():
        if path in existing:
            print(f"keep    {path.as_posix()}")
            continue
        print(f"create  {path.as_posix()}")
        if args.dry_run:
            continue
        text = template.read_text(encoding="utf-8")
        for key, value in values.items():
            text = text.replace(key, value)
        out = args.dest / path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
