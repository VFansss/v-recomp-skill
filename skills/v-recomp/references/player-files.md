# Recognising and loading the player's copy

*Last reviewed: 2026-12-23.*

Every project here asks the player for their own files. Addresses, patches and hooks are valid for one exact edition, so the program must know which one it received and say so clearly.

- [Which edition is it](#which-edition-is-it)
- [Hashes by platform](#hashes-by-platform)
- [Finding and importing the files](#finding-and-importing-the-files)

The table of platforms was collected for a game library tool, not tested in a recomp. PSP, ZIP and Windows executables were used in real projects.

## Which edition is it

1. **Read the cheap identity first**: disc serial, title in the header, version. It takes milliseconds and allows a precise message: "this is the Japanese edition, the European one is needed".
2. **Then compare a hash** when the exact build matters. Record ID, version, region, size and hash in `docs/LEARNINGS.md`.
3. Before patching at run time, check the expected bytes at that address. A hash of the whole file does not cover modified copies that load anyway.

A wrong edition, a modified file and an unsupported compressed format are three different messages.

| Platform | Where the identity is |
| --- | --- |
| PSP | `PARAM.SFO`: `DISC_ID`, `DISC_VERSION`. The `~PSP` header of `EBOOT.BIN` is readable even when the content is encrypted |
| PlayStation | `SYSTEM.CNF`, line `BOOT = cdrom:\SLUS_005.94;1`, which means `SLUS-00594`. Each disc of a set has its own |
| Any ISO 9660 disc | Volume name in sector 16: offset `0x8000` in an ISO, `0x9318` in a raw 2352-byte Mode 2 BIN |
| Game Boy Advance | Header: title `0xA0`, code `0xAC`, maker `0xB0`, version `0xBC` |
| Old Windows game | Size and SHA-256 of the executable, volume name of the disc |

Reading ISO 9660: a directory record of length 0 means "go on at the next 2,048-byte sector", not "end". File names end with `;1`. Extract with the whole path: two folders can both have an `EBOOT.BIN`.

## Hashes by platform

| Files | Common database | Hash |
| --- | --- | --- |
| Cartridges | [No-Intro](https://datomatic.no-intro.org) | CRC32, also SHA-1 |
| Discs | [Redump](http://redump.org) | SHA-1, one per track |
| Arcade | MAME of the **same version** as the set | CRC32 and SHA-1 of each chip |
| PC installers and programs | None | SHA-256 |

- Compare ignoring upper and lower case: databases disagree.
- A ZIP already lists the CRC32 of the files inside: read its directory, no need to unpack.
- NES files can start with 16 bytes of `iNES` header. Databases often give the hash without them.
- **A CHD does not have the hash of the original disc.** Take the hash before converting and keep it. Going back to several BIN files may not return identical ones.

## Finding and importing the files

- One order of search, written in `BUILDING.md`: command line option, environment variable, folder of the program, saved choice. Accept a folder, a ZIP, and a ZIP with everything inside one extra folder.
- When nothing is found, say on **screen** which files are missing and where they were looked for. A message in the console is invisible to players.
- For large files offer a choice: *copy* (works after the original is moved) or *use it where it is* (saves space).
- Import into a temporary place and swap at the end, so that a wrong file does not break a working installation.
- Files come from strangers: check every offset, size and count before using them, and limit the unpacked size of archives.
