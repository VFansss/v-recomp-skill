## Recompilation rules
- Public builds contain the interpreter or JIT, never code generated from the game. Generated code stays in the gitignored `work/`, and local AOT builds are never uploaded.
- The recompiler is pinned to a commit. Change it only through ordered files in `patches/`, applied by `build.py install frameworks`.
- Code the AOT or JIT cannot handle falls back to the interpreter. Test JIT results against the interpreter.
- Game-specific patches live in the game's profile and check known bytes at known addresses before changing anything.
- Files meant for an upstream project carry their own MIT header, are written without consulting GPL sources, and never receive code from the AGPL part.
