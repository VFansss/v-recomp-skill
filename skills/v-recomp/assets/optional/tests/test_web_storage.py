"""What the site keeps in the browser. All GitHub Pages sites of one owner share localStorage, databases, private files
and caches: every name must begin with this project's, and nothing may list or delete what belongs to the others.

Copy it to tests/test_web_storage.py, then set NAME and AT_LEAST. It reads the code without running it, and reports a
name it cannot work out: pass constants to these calls instead of hiding them behind a helper."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

NAME = "my-game"
AT_LEAST = 1  # named calls in the real code: write the true number, or a broken pattern passes by finding nothing

ROOT = Path(__file__).resolve().parent.parent
FOLDERS = ("web", "src")  # C++ too: EM_ASM blocks can use localStorage
SUFFIXES = {".js", ".mjs", ".ts", ".html", ".cpp", ".hpp"}
SKIPPED = {"node_modules", "third_party"}

OURS = re.compile("/?" + re.escape(NAME).replace(r"\-", "[-_.]") + "[-_./]")  # my-game- and my_game_ are both ours

# Calls that take the name of something stored, and that name.
NAMED = re.compile(r"(?:\.(?:getItem|setItem|removeItem|getFileHandle|getDirectoryHandle|removeEntry|deleteDatabase)"
                   r"|indexedDB\??\.open|caches\??\.(?:open|delete|has))\(\s*([^,()]+)"
                   r"|FS\.mount\(\s*IDBFS\s*,\s*\{[^}]*\}\s*,\s*([^,()]+)")
# Ways to reach data without naming it, so also the data of other sites.
GLOBAL = re.compile(r"(?:local|session)Storage\??\.(?!(?:get|set|remove)Item\b)\w+"
                    r"|(?:local|session)Storage\s*(?:\?\.)?\["
                    r"|\([^()]*\b(?:local|session)Storage\)"
                    r"|=\s*(?:window\.)?(?:local|session)Storage\b(?!\s*\??[.\[])"
                    r"|indexedDB\??\.databases|caches\??\.(?:keys|match)\b|Clear-Site-Data"
                    r"|\.(?:entries|keys|values)\(\)[^;\n]*removeEntry|\.remove\(\{\s*recursive")
# The one good use of caches.keys(): a service worker that deletes its own older caches, chosen by prefix.
OWN_CACHES = re.compile(r"caches\.keys\(\)[\s\S]{0,300}?\.filter\(\s*\(?(\w+)\)?\s*=>\s*\1\.startsWith\((\w+)\)"
                        r"(?:(?!\|\|)[\s\S]){0,200}?caches\.delete\(\1\)")


def values_of(name: str, source: str, depth: int = 0) -> list[str]:
    """How the texts behind an argument begin: a text, a constant, or a loop over constants. Empty when unknown."""
    name = name.strip()
    if text := re.match(r"[\"'`]([^\"'`$]+)", name):
        return [text[1]]
    word = re.fullmatch(r"(\w+)(?:\s*\+.*)?", name, re.DOTALL) or re.match(r"`\$\{(\w+)\}", name)
    if not word or depth > 5:
        return []
    if loop := re.search(rf"for \((?:const|let|var) {word[1]} of \[([^\]]+)\]", source):
        items = loop[1].split(",")
    else:
        items = re.findall(rf"\b(?:const|let|var)\s+{word[1]}\s*=\s*([^;\n]+)", source)
    return [value for item in items for value in values_of(item, source, depth + 1) or [""]]


def problems(source: str) -> list[str]:
    def ours(name: str) -> bool:
        values = values_of(name, source)
        return bool(values) and all(OURS.match(value) for value in values)

    if (own := OWN_CACHES.search(source)) and ours(own[2]):
        source = source.replace(own[0], "")
    found = [f"reaches everything: {match[0]}" for match in GLOBAL.finditer(source)]
    return found + [f"not a name of ours: {match[0]}" for match in NAMED.finditer(source) if not ours(match[1] or match[2])]


def sources() -> dict[str, str]:
    files = [path.relative_to(ROOT) for folder in FOLDERS for path in sorted((ROOT / folder).rglob("*"))
             if path.suffix in SUFFIXES and path.is_file()]
    return {file.as_posix(): (ROOT / file).read_text(encoding="utf-8") for file in files if not SKIPPED & set(file.parts)}


class WebStorageTests(unittest.TestCase):
    def test_every_name_is_ours(self) -> None:
        for file, source in sources().items():
            with self.subTest(file=file):
                self.assertEqual(problems(source), [])

    def test_the_check_finds_the_real_names(self) -> None:
        self.assertGreaterEqual(sum(len(NAMED.findall(source)) for source in sources().values()), AT_LEAST)

    def test_wrong_code_is_refused(self) -> None:
        for code in ('localStorage.clear()', 'localStorage["x"] = 1', 'localStorage.volume = 1', 'Object.keys(localStorage)',
                     'const all = localStorage;', 'localStorage.setItem("settings", 1)', 'localStorage.getItem(unknown)',
                     'const K = "other-x"; localStorage.getItem(K)', 'localStorage.setItem(`${x}-y`, 1)',
                     'indexedDB.databases()', 'indexedDB.open("saves")', 'indexedDB.deleteDatabase("/game")',
                     'caches.keys()', 'caches.open("v1")', 'caches.delete(key)', 'root.removeEntry("game.iso")',
                     'root.remove({ recursive: true })', 'FS.mount(IDBFS, {}, "/saves")',
                     f'for (const f of ["/{NAME}/a", "/b"]) FS.mount(IDBFS, {{}}, f)',
                     'const P = "other-"; caches.keys().then((all) => all.filter((n) => n.startsWith(P)).map((n) => caches.delete(n)))',
                     f'const P = "{NAME}-"; caches.keys().then((all) => all.filter((n) => n.startsWith(P) || n).map((n) => caches.delete(n)))'):
            self.assertTrue(problems(code), code)

    def test_right_code_passes(self) -> None:
        for code in (f'localStorage.setItem("{NAME}-volume", 1)', f'const K = "{NAME}-x"; sessionStorage.removeItem(K)',
                     f'const P = "{NAME}-"; caches.open(P + "v1"); caches.open(`${{P}}v2`)',
                     f'FS.mount(IDBFS, {{ autoPersist: true }}, "/{NAME}/saves")',
                     f'const P = "{NAME}-"; caches.keys().then((all) => all.filter((n) => n.startsWith(P) && n !== now).map((n) => caches.delete(n)))'):
            self.assertEqual(problems(code), [], code)


if __name__ == "__main__":
    unittest.main()
