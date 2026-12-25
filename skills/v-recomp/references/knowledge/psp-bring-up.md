# PSP: from first boot to a playable game

*Last reviewed: 2026-12-26.*

What the PSP side must do, and how to find out why a game is stuck. Read [psp.md](psp.md) first: it says which framework and repositories to use.

**Where this comes from.** Only the entries marked *hell2k* or *bomb2k5* were met in our own work, each in that one game. The others are summarised from ports by other people, who documented them well and use MIT licenses: [PSPRecomp-Research](https://github.com/SaintlySinnerA1/PSPRecomp-Research) (*Coded Arms*, *Monster Hunter Freedom Unite*), [psp-web-recomp](https://github.com/snuri00/psp-web-recomp) and [wtf-psp-recomp](https://github.com/sp00nznet/wtf-psp-recomp). Treat them as strong hints, not as facts verified here.

- [Finding why it is stuck](#finding-why-it-is-stuck)
- [Analysis and generated code](#analysis-and-generated-code)
- [Threads, interrupts, callbacks](#threads-interrupts-callbacks)
- [Files, modules, network](#files-modules-network)
- [Saves](#saves)
- [Graphics](#graphics)
- [Audio, movies, text](#audio-movies-text)
- [Diagnostics worth having](#diagnostics-worth-having)
- [Longer reading](#longer-reading)

## Finding why it is stuck

1. **Where is everyone?** List all threads with state, program counter and what they wait for.
2. **What is the waiter waiting for?** Disassemble around that address. Translate import stubs into function names with a NID table.
3. **Who should wake it?** Look for the other side: the same event bit, semaphore or callback. A game's state machine is usually one byte and a jump table: read each state.
4. **What does our system do differently from the hardware?** Compare the return value, the timing, the delivery of a callback.

General rules for this kind of search, such as distrusting your own trace, are in [testing.md](../testing.md#finding-the-cause-of-a-hang).

The unmodified game works on real hardware. If it does not boot, suspect the system calls or the CPU before patching the game.

## Analysis and generated code

| Symptom | Cause and fix |
| --- | --- |
| Thousands of unsupported instructions | One executable segment holds code **and** data. Limit the code range to `.text` |
| "All PSP threads completed" at address 0 right after boot | `.sceStub.text` was inside the code range, so calls to the system never reach it. Leave it out |
| "No function at 0x..." with an address in `.data`; or objects that are all zero | Metrowerks puts static constructors in `.data`, just before the constructor table. Add those ranges, and check that the constructors really run |
| Control goes silently to the wrong place | A computed or backward jump into the middle of another function. Every label that can be reached must be dispatchable |
| Stack grows at every call | `$ra` not set by a call, a lost delay slot, or a `jr $ra` used as a plain jump. A check of the stack pointer before and after each call finds the function |
| Garbage pointers at the start of a thread | A new thread must receive the module's `$gp`, and `$k0` must point to its thread block |
| System calls with many parameters misbehave | Arguments 5 to 8 are in `$t0`–`$t3`, not on the stack |
| Wrong matrices, colours or text | Vector unit details: `vmmul` transposes its first operand, which lane `vidt` sets, prefixes. Test against results captured on hardware, such as [pspautotests](https://github.com/hrydgard/pspautotests) |
| Heap allocation fails | The game's heap grows beyond the size declared in the executable. Map enough memory |
| Compiling uses all the memory | About 0.7–1.1 GB per job for generated files. Limit parallel jobs, use `-O1` while porting |
| Program or build cannot write its files | Windows' Controlled Folder Access protects Documents. Work elsewhere |

Two habits that save days: list **every** import without an implementation at once (PSPRecomp-Research's `tools/missing_imports.js`) instead of fixing one crash at a time, and link a small program that registers all generated functions without starting the game.

## Threads, interrupts, callbacks

- **The main loop may wait for an interrupt handler.** Some games never call `sceDisplayWaitVblank*`: they count frames in a vblank sub-interrupt handler or in a VTimer. Run both.
- **Do not switch thread inside a handler.** When a handler wakes a thread or changes a priority, postpone the switch until it returns.
- **Callbacks run only on the thread that created them**, while it is in a wait whose name ends in `CB`. *Every* such wait must deliver the pending ones and then resume waiting. Handling only the vblank wait made one game believe there was no memory stick.
- **An endless wait must stay endless.** A safety limit that returns "timeout" gives the game an empty request it never checks.
- **Reading files takes time on a real PSP.** When everything finishes at once, tasks run in an order the hardware never produces, and data is corrupted now and then. Add a plausible delay: about 4 ms to open from disc, 10 ms from the memory stick. A delay in proportion to the size also works (*bomb2k5*): 100 us plus one for every 8 bytes, which is 8 MB/s and still much faster than a UMD (about 1.4). Without it the music thread crashed right after a scene change, because the game freed memory that the thread was still using.
- **Every other frame uses its whole time budget** (*bomb2k5*). The game waits by calling `sceKernelGetSystemTime` in a loop, while the host keeps the time still at the end of the frame. After 8 questions less than 50 us apart, let the call sleep 100 us.

## Files, modules, network

- Games may read raw sectors through paths like `disc0:/sce_lbn0x..._size0x...`. The first sector comes from `st_private[0]` of `sceIoGetstat`: fill it in.
- Libraries by Sony that the game loads from its disc are already covered by your implementation: report that the load worked. They can be plain ELF files, and the host then takes them for the game's code: `module LIBATRAC3PLUS.PRX has no recompiled code` (*bomb2k5*). Answer the module calls yourself.
- **Music ends early, then a crash about 30 s later** (*bomb2k5*): `sceIoPollAsync` returned 0 with no read in progress, and the game took it for "new data". Return `0x8002032A`.
- `sceKernelLoadModuleByID` receives a handle of the virtual disc, not only of ordinary files.
- Memory stick callbacks are registered with `sceIoDevctl` codes `0x02015804` and `0x02415821`, and notified with 1. The disc callback is notified with `0x22`, the power one with `0x1084`. "There is no Memory Stick inserted" (*bomb2k5*): `sceIoDevctl` `0x02025801` on `mscmhc0:` must also write the answer, 4.
- Network functions the game imports but does not need: return `0x80410001`. The game shows its own "no network" message and goes on.

## Saves

| Symptom | Cause and fix |
| --- | --- |
| The game insists that a save exists, or repeats the save screens | A missing save must return `0x801103C7` when asked for sizes, `0x80110307` when loading |
| The program stops while saving on Windows | The save name `<>` means "no suffix". Treat it as empty, and remove characters Windows does not allow |
| A dialog never closes | The game expects the states INIT, VISIBLE, QUIT, FINISHED, NONE, in this order |
| "New game" never continues (*bomb2k5*) | The system keyboard (`sceUtilityOsk*`) wants an answer too: go through the states and return a name, first a fixed one, then [the player's](../running-game.md#speed-menus-and-options) |
| A failed write stops the program | Return an error to the game instead |
| A save received from another device is not listed | `PARAM.SFO` is missing: have default values ready |
| A test overwrote the player's real save | It happened. Tests always run on a **copy** of the save folder |

## Graphics

- The stencil is stored in the **alpha of the framebuffer**. Writing the alpha of the drawn pixel there makes the whole scene glow.
- Blend with full alpha and reduce it to the framebuffer's format only when storing. The opposite turns a 63% shadow black.
- Commands often missing: block transfer (`0xEA`), Bezier and spline patches, lines and line strips, palette and texture flush. **Log each unhandled command once.**
- A game can copy the picture on screen into memory and use it as a texture. A GPU renderer must then read the picture back.
- Free finished display lists. With eight places and none released, the game ran at full speed and every later frame was silently dropped: it looked slow.
- `PRIM` moves the vertex address forward, and games draw several in a row from one address.
- Raise the resolution by whole multiples only.
- If the game changes framebuffer without waiting for the vblank, limit the speed there.
- Replacing a texture (*hell2k*): change every copy in RAM and VRAM and clear the texture cache, or the old one comes back.
- To find which draw is wrong, skip draws by halves, keeping the first ones that clear the screen.
- **Metal looks like grain or static** (*bomb2k5*): texture mapping mode 2. Normalise the normal after the world matrix, because models can be scaled (655 times there); command `0xC1` chooses the two lights; each coordinate is `(1 + cos) / 2`.
- **A thin diagonal line in translucent rectangles** (*bomb2k5*): a software renderer needs the top-left rule, with whole-number edges.
- **Software drawing on every core** (*bomb2k5*): queue the triangles, give each thread a horizontal band, and draw the queue before anything reads that memory. From 10.2 to 4 ms on 6 cores. Checked inside one run by drawing 6,000 queues both ways and comparing the memory.

## Audio, movies, text

- The game may measure time by counting mixed samples: if audio output is slow, a sound never ends and the game waits forever.
- **Sound breaks only when a scene loads** (*bomb2k5*): the time limit of a frame was checked every 1,024 calls of the interpreter, but one call can last a millisecond, so a frame allowed 40 ms took up to 340. Check after every call and allow less than a vblank, 14 ms: from 8 gaps to none in 5,000 frames.
- An ADPCM voice ends when its data says so, even when its loop mode is on.
- **Movies stay black** (*bomb2k5*): give the decoder whole pictures, each beginning with NAL type 9, and free the packets of the ring buffer only when their pictures have been returned. The game takes an empty buffer for the end of the movie.
- **The whites of a movie burn** (*bomb2k5*): the H.264 header declares full range colours. Do not convert from 16–235.
- A video width of 0 means "the default".
- A decoder that looks for movies as separate files finds nothing when they are inside an archive. Export them once, or feed it from memory.
- Firmware fonts cannot be shipped: draw with a free font. Report as maximum width the widest ASCII letter, not the font's own maximum, or menus spread out.

## Diagnostics worth having

Switches by environment variable, listed in one document:

- list of threads and waits; one line per missing import;
- input from a script, counted in vblanks (`vblank:buttons:frames`), or from a file read while the game runs. A fixed clock alone does not make two runs equal: [four things must be fixed](../running-game.md#runs-that-repeat-exactly);
- screenshots at given vblanks, joined in one sheet; read the text on the **full-size** picture, not on the thumbnail;
- memory snapshots while standing, walking and stopped: the values that change only while walking are the position;
- who writes this address; which draw uses this texture; how often each system call runs, without cutting the list.

Traps: with no frame limit, audio is dropped and the recording is silent, so it proves nothing about sound. A screenshot at every frame filled 21 GB. Yes/No questions usually start on **No**. Heavy logging changes the timing, and with it the result.

## Longer reading

| Document | For |
| --- | --- |
| PSPRecomp-Research [`docs/PORTING_PLAYBOOK.md`](https://github.com/SaintlySinnerA1/PSPRecomp-Research/blob/main/docs/PORTING_PLAYBOOK.md) | Symptom, cause and fix with exact error messages. Search it for the text of the error |
| Same, `docs/DIAGNOSTICS.md`, `docs/TESTING.md`, `docs/ADDING_A_GAME.md` | Switches, repeatable tests, checklist for a second game |
| Same, `profiles/mhfu/LEARNINGS.md` | A whole port told day by day, with 298 overlays and an encrypted archive |
| psp-web-recomp `docs/internals.md` | How the browser version works |
| wtf-psp-recomp `psprecomp/docs/` | Containers, threads, and `BRINGUP.md`: a long search with its mistakes left in |
| Yakumo `docs/` | Packages for players on Linux, macOS and Android |
