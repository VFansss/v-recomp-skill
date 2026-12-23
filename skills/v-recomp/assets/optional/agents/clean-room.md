## Clean-room rules (non-negotiable)
- Allowed: running the original, observing its behaviour, and temporary screenshots in the gitignored `.local/tmp/` for measuring. Delete them when done.
- Allowed: the player's file as in-memory input when testing the importer by hand.
- Forbidden: decompilers, disassemblers, hex dumps, `strings`, `objdump`, symbol files, and leaked or decompiled sources of the original.
- Forbidden in the repository: original assets, screenshots of the original, local paths to it, download links, trademarks. Use generic names.
- Write `docs/SPEC_<game>.md` with measured numbers before the code. If something cannot be observed, ask the owner.
- The project is playable with original artwork. Importing the player's files is optional and happens only on their device.
