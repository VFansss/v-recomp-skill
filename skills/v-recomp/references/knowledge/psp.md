# PSP recompilations

*Last reviewed: 2026-12-26.*

Learned in [hell2k](https://github.com/VFansss/hell2k) (*WTF: Work Time Fun*) and in [bomb2k5](https://github.com/VFansss/bomb2k5) (*Smart Bomb*), built on it. Facts about one game stay in its `docs/LEARNINGS.md`; here is what another PSP game can use. When the game starts to run and something is wrong, go to [psp-bring-up.md](psp-bring-up.md). To script it, change it or make it playable by touch, go to [running-game.md](../running-game.md).

- [Reference repositories](#reference-repositories)
- [How the pieces fit](#how-the-pieces-fit)
- [First steps with a new game](#first-steps-with-a-new-game)
- [Code overlays](#code-overlays)
- [JIT: which one](#jit-which-one)
- [A second game](#a-second-game)
- [Traps](#traps)
- [Measured results](#measured-results)
- [Not known yet](#not-known-yet)

## Reference repositories

Clone the useful ones into `.references/`. The commit is the one studied for hell2k: newer versions may have moved files or fixed problems listed here, so look at what changed before choosing a commit.

| Repository | Commit | License | What to take from it |
| --- | --- | --- | --- |
| [jessicanataliagta/PSPRecomp](https://github.com/jessicanataliagta/PSPRecomp) | `f6e7d41` | MIT | **The framework.** `psp_analyze` finds functions, `psp_recomp` turns MIPS into C++, `psprecomp_core` runs it |
| [snuri00/psp-web-recomp](https://github.com/snuri00/psp-web-recomp) | `37826ab` | MIT, `at3_standalone` LGPL-2.1+ | **The best starting point.** Framework fixes in `patches/` (`0006` game modules, `0010` interpreter), PSP system calls and WebGL2/GLES3 graphics in `profile/host/` (`kernel`, `ge`, `ge_gl`, `ge_worker`, `sas`, `atrac`, `savedata`, `mpeg`) |
| [TeamGDB/Yakumo](https://github.com/TeamGDB/Yakumo) | `1d461e1` | MIT, `adhoc/` GPL-3.0 with Classpath exception | Native SDL3 layer, Android touch and packaging, reading an ISO directly, PSMF and H.264 video, save encryption, overlays |
| [SaintlySinnerA1/PSPRecomp-Research](https://github.com/SaintlySinnerA1/PSPRecomp-Research) | `ec07ac4` | MIT | More system calls, `configs/nids.csv` (names of PSP functions), the `GameAdapter` pattern, overlays, and the best written notes on what breaks: see [psp-bring-up.md](psp-bring-up.md#longer-reading) |
| [sp00nznet/wtf-psp-recomp](https://github.com/sp00nznet/wtf-psp-recomp) | `4a14da0` | MIT, strict clean room | Disc notes for the same game. Accepts only MIT work: see [legal.md](../legal.md) |
| [Liquid-co/OpenSave](https://github.com/Liquid-co/OpenSave) | `e648526` | MIT | Model for save synchronisation, on any platform |
| [hrydgard/ppsspp](https://github.com/hrydgard/ppsspp) | none pinned | GPL, check each file | Reference for how the hardware behaves, and can dump a decrypted executable. Not for files meant to stay MIT |
| [hell2k](https://github.com/VFansss/hell2k) | latest | AGPL-3.0-only, `src/jit/` and marked files MIT | All of the above joined together: web, Android, Windows, JIT, saves, headless tests |
| [bomb2k5](https://github.com/VFansss/bomb2k5) | branch `feature/bring-up` until its first release reaches `master` | AGPL-3.0-only, `src/jit/` MIT | A second game on hell2k's host as a submodule: ordered patches, a faster JIT, movies, touch, repeatable runs |

**Leave out when copying.** Some of these repositories contain parts that must not reach a public project: other licenses (Yakumo `adhoc/`, psp-web-recomp `at3_standalone`, and the Cloudworks shaders in PSPRecomp-Research, CC BY-NC-SA) and console keys (Yakumo `savedata_crypto.cpp`, wtf-psp-recomp `keys.h`).

## How the pieces fit

```
player's ISO -> executable -> interpreter / JIT / local AOT -> system calls (HLE) -> graphics, audio, input -> SDL3 or browser
```

- PSPRecomp is pinned to a commit; fixes are ordered files in `patches/`, applied by the builds that need them.
- The public build contains the interpreter and the JIT, never code generated from the game. AOT is for the player's own machine.
- Most work on a new game is in system calls and graphics, not in the CPU.

## First steps with a new game

1. **Identify the disc**: ID, `DISC_VERSION`, SHA-1. Addresses hold for one edition only: see [player-files.md](../player-files.md).
2. **Find the executable.** `PSP_GAME/SYSDIR/BOOT.BIN` is often a plain ELF. In some dumps it is zeroed, and `EBOOT.BIN` must be decrypted by the user with an external tool (`pspdecrypt`, or a PPSSPP dump). No keys in the repository. The `~PSP` header states the decrypted size: check the result against it.
3. **Check the ELF type.** A fixed-address `ET_EXEC` and a relocatable PRX load differently.
4. **List the imports** and compare them with what psp-web-recomp and PSPRecomp-Research already implement. hell2k needed 235; 170 were already there. bomb2k5 needed 184, and hell2k's host had 162. This gives a real estimate of the work, but present does not mean right.
5. **Boot headless with the interpreter only**, dump frames to images, then run the same thing in WebAssembly and measure.
6. **Look for overlays** in the game's archives before trusting any "all functions found" count. Many empty sections in the ELF are a hint that they exist.
7. Try AOT only if the game is still too slow. hell2k made it, then took it out of its normal builds: the interpreter reaches 60 FPS on Windows and the JIT does on an ARM64 phone (Pendemonium, OnePlus Nord 2), while AOT made private builds take about an hour. Heavier games may still need it.

## Code overlays

Some games load different code at the same address, for example one overlay per minigame.

- hell2k's are GZIP files that unpack to CodeWarrior `MWo3` overlays: magic, version, load address, code size, BSS size, in a 64-byte header.
- Recompile each overlay separately and choose the right one at run time by a hash of the code in memory. The address alone is ambiguous.
- hell2k uses FNV-1a on the first 256 bytes. Compute it when the overlay is loaded, not at every call.
- Every cache of decoded or compiled code must notice when an overlay is replaced.
- Install hooks and patches only in the main module, or apply them again after each load: they vanish with the overlay. Before patching, check the bytes that should be there.

## JIT: which one

**Measure the interpreter first, and then the JIT on the same scenes: it can make a game slower.** Two exist, both MIT, young, home-made and proven on one game each. Look also for a more mature one with a compatible license.

| | PSP-V-JIT, hell2k's `src/jit/` | Region JIT, bomb2k5's `src/jit/` |
| --- | --- | --- |
| Translates | One basic block at a time, each a WebAssembly module | Whole functions: everything reachable from a hot address without calls |
| Code that changes ([overlays](#code-overlays)) | Handled, in hell2k's memory window | **Not handled.** It needs a fixed range whose code never changes |
| Results | hell2k: 60 FPS on a phone | bomb2k5's first level in a browser: from 20 to 8–13 ms per frame, from 78% to 100% of the speed. On a phone the owner found it excellent; not measured |
| In bomb2k5, in Node | 20–72 ms per frame, against 10–24 with the interpreter alone | Faster than the interpreter |

- **A game with overlays** needs PSP-V-JIT, or first a way to discard translated code in the other one when code is loaded. Otherwise it could run the code of the previous minigame.
- **A game without overlays:** start from bomb2k5's.
- The two were never compared on a phone, nor on hell2k. "Slower" was measured in one game: 3,294 blocks refused and 23.6 million returns to the interpreter, because every jump left WebAssembly.
- Both compile for the browser and ARM64 only. On Windows the interpreter has been enough for both games.

### PSP-V-JIT

Static library `pspvjit`, documentation in [`docs/PSP-V-JIT.md`](https://github.com/VFansss/hell2k/blob/master/docs/PSP-V-JIT.md).

- It compiles hot code to WebAssembly in browsers and to ARM64 on phones. x86-64 has no backend and runs the interpreter.
- It handles the CPU only. The host supplies memory, system calls, graphics and audio.
- Its version is a date in `VERSION.txt`, separate from the application's. Print it in diagnostics.

To use it in another game:

1. **Adapt overlay detection first.** The current code assumes overlays at `0x09F00000` and above, and samples bytes in hell2k's window (`0x09F19200`). A game that replaces code elsewhere would run stale code.
2. Call `pspvjit::reset_jit()` when the session restarts.
3. In the browser, export `wasmMemory` and `wasmTable`, allow table growth, and give generated modules the same shared-memory setting as the main one. hell2k's flags: `-sALLOW_TABLE_GROWTH=1`, `-sEXPORTED_RUNTIME_METHODS=wasmMemory,wasmTable`, `-pthread -fwasm-exceptions -msimd128`.
4. On ARM64 keep the write/execute switching and the instruction cache flush. Test on a real phone: a successful build proves nothing here.
5. Keep the test that runs generated WebAssembly in Node and compares it with the interpreter bit for bit. Keep a runtime switch to turn the JIT off.

### How the region JIT works

- **Whole functions, not blocks**: a `loop` with a `br_table`, with forward jumps as direct branches.
- They go into the program's own `wasmTable` (`-sALLOW_TABLE_GROWTH=1`), so C++ calls them as ordinary function pointers.
- `WebAssembly.instantiate` is asynchronous, and the interpreter goes on meanwhile.
- A rare instruction calls the interpreter for that single instruction. The translator stays small and refuses nothing.
- **One translator for two targets**: the ARM64 part takes the WebAssembly functions as input, so rules and tests are the same.
- Dead end: tail calls between regions cut the passages through C++ from 182 to 3 million and saved no time. Count time, not calls.

### Traps for anyone changing a JIT

- **A JIT that silently stops.** Symptom: excellent speed, but 4 to 5 s of black when a level loads. The 32 MB of ARM64 code were full after about 4,100 regions, and each new one was refused and marked "do not try again". Skip addresses that meanwhile became part of another region; when full, discard everything and start again, never while translated code waits for a system call; translate during a long frame too (one region every 2,048 interpreted blocks). The worst loading frame fell from 5,021,055 to 34,197 interpreted blocks. A second cause of black screens is in [running-game.md](../running-game.md#long-waits-that-are-not-slowness).
- C++ exceptions cannot cross generated code. Keep the exception aside in the helper, and throw it again after the generated code has returned.
- **When a cold block goes to the interpreter, run one block and return.** If the interpreter keeps looping, hot inner loops never come back to the dispatcher and are never compiled.
- A slow memory access inside a branch delay slot must resume from the **branch**, or the jump is lost. Keep the "branch taken" flag in a register used for nothing else.
- **Cache size:** 4,096 blocks filled up during boot and menus. hell2k runs with 16,384 blocks, a threshold of 256 executions and 16 MB of ARM64 code. In copies made before 2026-12-23 a default-constructed `JitConfig` holds older, smaller values (64 and 4,096): there, start from `jit_config()` and change only what you need.
- Check which code overlay is loaded outside the inner loops, and link blocks directly to each other.

**Testing it**
- Random programs against the interpreter, with a test that removes instructions from a failing program by itself: 30 lines of noise became 4 that named the bug.
- The reference can be wrong too. The interpreter caches decoded blocks and checks only their first and last word: make it forget addresses that the test uses again.
- **ARM64 without an ARM computer:** the Unicorn emulator, loaded only by the tests. Empty its translation cache every 50,000 calls (`UC_CTL_TB_FLUSH`) or it crashes. It is too slow for whole sessions: imitate a slow phone with a smaller time budget per frame instead. Unicorn is GPL: the variable that enables it must be unset for every build that is distributed.
- Results may differ in the sign of a not-a-number, and in the last bit without `-ffp-contract=off`: see [testing.md](../testing.md#deterministic-simulations).

## A second game

PSPRecomp-Research first copied its host code for the second game. Of about 88 files, 79 stayed identical, every fix was made twice, and the copies drifted apart. It then moved to **one shared host with a small adapter for each game**: names, required files, code range, hooks, and a few moments where the game can step in (start, before input, every vblank, after the frame).

**bomb2k5 did it with hell2k and it worked.** hell2k is a Git submodule, linked as the library `hell2k_host`. What only the new game needs is registered over the host's functions at start, and changes to the host are ordered files in `patches/`: 16 after two days, with no conflicts. From nothing to a first bomb played on Windows and in the browser took one day. How to handle the patches: [build-py.md](../build-py.md#a-framework-as-a-submodule-with-patches). Moving the pinned commit under them has not been tried.

Run the tests of **both** games after changing the shared part.

## Traps

| Symptom | Cause and fix |
| --- | --- |
| Out of memory in a game that should fit | Memory reserved from the default PSP base instead of the lowest `PT_LOAD` address of an `ET_EXEC` |
| Thousands of tiny generated files | The unit size of `psp_recomp` is in **bytes**, not functions. `0x4000` gave about 64 files, `64` gave 15,810 |
| "Not lowered yet" or "invalid internal function entry" in AOT | Send that address to the interpreter instead of stopping |
| One scene crashes on an unknown opcode | Rare vector instructions such as `vcrs.t` and `vdet.p`. Scan the whole executable for unhandled ones once |
| Black or old textures after a scene change | Graphics command `0xCB` (texture flush) ignored |
| White backgrounds | A texture near the end of VRAM rejected as out of bounds. Clamp it |
| Audio slow, with a buzz | Each stream must start where its previous block ended, not at the current time. How to measure it: [testing.md](../testing.md#sound) |
| Game slightly too fast or slow | The PSP runs at 59.94 Hz. Do not follow the screen: phones have 90 or 120 Hz |
| Web build with threads is slow | Memory growth together with threads. Use a fixed size: 256 MB was enough |
| `posix_memalign` or `localtime_r` missing on Windows | Use `_aligned_malloc` with `_aligned_free`, and `localtime_s`. Give the headless program an empty OpenGL layer |
| Firefox much slower than Chrome | It checks an index buffer again after each change: rotate a few small ones. Drawing from a worker (OffscreenCanvas) fell to about 24 FPS in hell2k, at any resolution: there it draws from the main thread |
| Movies missing in the browser | Split the PSMF file and give the H.264 stream to WebCodecs |
| Imported save is overwritten | The game holds the save in RAM. Restart it after importing |

Debug modes and cheats use a separate save folder, so they cannot damage the player's progress.

## Measured results

From hell2k, a 2D-heavy game, unless another is named. Treat them as orders of magnitude.

| What | Result |
| --- | --- |
| Interpreter in WebAssembly | 0.6 ms of CPU per frame, 1.17 MB |
| Same with AOT | 25.83 MB, and not publishable |
| Caching decoded blocks in the interpreter | 2.2 times faster in normal play, 5.75 during loading |
| ARM64 JIT on a mid-range phone (OnePlus Nord 2) | 60 FPS |
| bomb2k5 (3D), interpreter in WebAssembly, title and menus | 8–14 ms of CPU per 1/60 s; 20 in the first level |

## Not known yet

- Each JIT is proven on one game only, and they were never compared on the same phone.
- Heavy 3D games: psp-web-recomp runs two God of War titles, but with local AOT, not with an interpreter or JIT.
- Local multiplayer between players: Yakumo's `adhoc/` is the reference, with its own license.
