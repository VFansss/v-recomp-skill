# Clean-room reimplementation (black box)

*Last reviewed: 2026-12-23.*

Learned in [colline](https://github.com/VFansss/colline): classic board and card games rewritten for the browser by only **watching** the originals. The interface is Svelte and Canvas, but the method works with any technology.

**Use it only for simple games**, whose rules are visible or already well known. It worked in colline because those games are easy to understand from the outside.

For a complex game, do not recommend it. The author also tried a strict clean room on one, with one agent analysing and another writing from specifications only, and the result was poor. Use [windows-games.md](windows-games.md) instead, unless the owner has a specific reason and accepts the risk.

## Rules

**Allowed**
- Run the original and observe rules, edge cases, timing, animations, menus, shortcuts.
- Take temporary screenshots in a gitignored folder (`.local/tmp/`) to measure pixels and colours. Delete them at the end.
- Use the player's file as input for testing the importer, in memory.

**Forbidden**
- Decompilers, disassemblers, hex dumps, `strings`, `objdump`, symbol files, or reading leaked or decompiled sources. **REA and Ghidra are out.**
- Original images, sounds, fonts, binaries or screenshots in the repository, tests or fixtures.
- Local paths of the original, download links to it, and trademarks in names, code or text.

These rules go in the project's `AGENTS.md` before any work (ready to paste: `assets/optional/agents/clean-room.md`), because one slip cannot be undone. When something cannot be seen from the outside, ask the user. Do not guess, and do not look inside.

This is a strict working discipline, not a legal guarantee. The same agent observes and writes the code, so do not call it a two-team clean room.

## Workflow for each game

1. **Observe and write `docs/SPEC_<game>.md`.** Use numbers: sizes, coordinates, colours, times in milliseconds, limits of every option, state changes, shortcuts, edge cases. "164 x 207 px at 9 x 9 cells" can be tested; "small window" cannot.
2. **Rules first, with tests**: state, scoring, random numbers, timers. No graphics.
3. **Rendering** at the exact sizes of the spec, with original artwork.
4. **Interface**: menus, dialogs, touch controls.
5. **Optional import** of the player's own files.
6. **Compare** with the measurements in an automated browser, then fix the differences.
7. **Clean up**: delete the screenshots, check `git status`, search for local paths, including in documents and saved prompts.

One branch per game and one commit per step.

## Prompt to start a game

A template for the user. Replace the parts in `<...>` and send it in chat. Do not commit the filled-in version, because it contains a local path.

```text
Follow AGENTS.md strictly. Work on a new branch, feature/<game>.

Local black-box reference (never write this path in the repository, tests or docs):
<path to the original on this computer>

Goal: rebuild <generic game name> with the same layout, proportions, colours,
menus, options, shortcuts and behaviour. Leave out: <for example, the Help menu>.

Limits:
- Observe only. No disassembler, hex dump or asset extraction.
- Default artwork is original, at the same pixel sizes. The player's own files
  are an optional import, read only on their device.

Work in this order, with a clean commit after each step once checks, tests,
build and git status are fine:
1. Run the original without blocking the session, and close it at the end.
   Measure in .local/tmp/ and write a precise docs/SPEC_<game>.md:
   window and board sizes, spacing, colours, every menu entry and option,
   shortcuts, rules, edge cases, animations and their timing.
2. Rules, with tests: random numbers, scoring, undo, timers.
3. Rendering and input, including touch.
4. Interface: menus, dialogs, status bar.
5. Optional import of the player's files, if the game has any worth importing.
6. Compare with the measurements, fix every difference, delete the screenshots.

If you cannot capture the window, or a behaviour is unclear, stop and ask me
instead of guessing. Stop as well for any doubt about the legal limits.
```

## Design choices worth reusing

- **Playable immediately** with original or generated artwork. The player's files only replace the look (BYOR, "bring your own resources"). A public link then works for everyone, with no game data needed.
- **Import happens on the player's device.** Nothing is uploaded. Treat the file as hostile: check every offset and size.
- **Layers depend in one direction:** interface, then renderer, then rules. The rules know nothing about the screen.
- **Repeatable randomness:** 32-bit arithmetic made explicit (`Math.imul`, `| 0`, `>>> 0` in JavaScript), so a seed gives the same game everywhere.
- **Whole-number logical resolution**, scaled at the end.
- **Fast-changing state stays out of the UI framework.** The interface receives only slow values such as score and seconds.
- **Two web outputs:** a normal site, and one self-contained HTML file that opens by double click.
