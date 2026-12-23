# Clean-room reimplementation (black box)

*Last reviewed: 2026-12-23.*

Learned in [colline](https://github.com/VFansss/colline): classic board and card games rewritten for the browser by only **watching** the originals. The interface is Svelte and Canvas, but the method works with any technology.

**Use it only for simple games**, whose rules are visible or already well known. It worked in colline because those games are easy to understand from the outside.

For a complex game, do not recommend it. Use [windows-games.md](windows-games.md) instead, unless the owner has a specific reason and accepts the risk. A stricter form with two roles exists, but it did not go well: see [Two-role clean room](#two-role-clean-room-reference-only).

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

## Proving that it looks the same

A rewrite was declared "pixel-perfect" several times and was visibly wrong. The tests compared its screenshots with **its own** earlier ones, or counted pixels that were not empty.

- Compare with a capture of the **original**, at the same size and moment, and show the difference to the user. Without such a capture, say "not compared".
- List every picture and state the game has, and tick them one by one. What is not on the list is never checked.
- Do not deduce transparency from a range of colours. "Everything reddish is background" also erased the red objects. Use the format's own rule: palette index, exact colour key, or alpha.
- Do not invent a tint because it seems plausible: read the palette.

## Design choices worth reusing

- **Playable immediately** with original or generated artwork. The player's files only replace the look (BYOR, "bring your own resources"). A public link then works for everyone, with no game data needed.
- **Import happens on the player's device.** Nothing is uploaded. Treat the file as hostile: check every offset and size.
- **Layers depend in one direction:** interface, then renderer, then rules. The rules know nothing about the screen.
- **Repeatable randomness:** 32-bit arithmetic made explicit (`Math.imul`, `| 0`, `>>> 0` in JavaScript), so a seed gives the same game everywhere.
- **Whole-number logical resolution**, scaled at the end.
- **Fast-changing state stays out of the UI framework.** The interface receives only slow values such as score and seconds.
- **Two web outputs:** a normal site, and one self-contained HTML file that opens by double click.

## Two-role clean room (reference only)

**Not a recommended default.** The author tried it on a complex game and the result was poor. It is described here so that it can be evaluated, not applied by habit.

The difference from the method above: someone **may** read the executable, but never the person or agent who writes the code.

| Role | Can read | Produces | Never |
| --- | --- | --- | --- |
| Analyst | Original files, REA, Ghidra | Specifications in plain words: rules, formulas, tables, coordinates, states | Decompiled code, tool-made names, addresses or original text in the specifications |
| Developer | Specifications, free assets, the project's code | Original code and tests | Opening the original files or the analyst's private notes |

- The analyst's notes and coverage list stay in a gitignored folder.
- Use separate agent sessions, with the original files out of the developer's reach. One session that plays both roles separates nothing.
- Every test cites the specification it checks. If the specification did not change, a failing test means the code is wrong: do not weaken the test.

### Is it useful in this project?

Answer this with the owner before adopting it, and write the decision in `docs/LEARNINGS.md`:

1. **Is there a concrete reason** for the separation, such as an upstream that requires it or a specific legal concern? "It sounds safer" is not enough.
2. **Can the game be described completely in words?** Everything the specification forgets is lost, because the developer cannot go and look. In complex games the details that make it feel right are the first to go.
3. **Is the extra work acceptable?** Every doubt goes back to the analyst, the specification and then the code.

| Situation | Use |
| --- | --- |
| Simple game, rules visible from outside | Black box, as described above |
| Complex game, no concrete reason for separation | [windows-games.md](windows-games.md) |
| Complex game with a concrete reason | Two roles, first on **one small part** of the game. Continue only if the result is good |

If it is already in use and the results are poor, say so early and propose changing method.
