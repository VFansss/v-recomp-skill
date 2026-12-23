# Linux and macOS

*Last reviewed: 2026-12-23.*

> **Placeholder.** These platforms have not been a priority so far, so there is little experience to pass on. Fill this in when a project really ships them, and do not present the notes below as a tested procedure.

## Current position

- Keep the code portable and let CI build and test both. This is cheap and finds real bugs, such as file name case.
- Do not publish packages by default. Publish one only when the owner asks and someone has played it on a real machine; call it beta until then.
- smashset-forever has published a macOS beta: start from its `build.py` and release workflow.

## To be decided

- Linux package format: archive, AppImage or Flatpak. Minimum distribution version.
- macOS: `.app` bundle, signing and notarization (needs a paid Apple account), Intel support.
- Where saves go, how the player selects the game files, controllers.
- Who tests, and on which machine.
