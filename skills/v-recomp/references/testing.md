# Testing and debugging without a person at the screen

*Last reviewed: 2026-12-23.*

An agent cannot see the window or hear the sound, so every project needs ways to turn a picture, a sound or a browser session into something it can read. Everything here was used in a real project unless it says otherwise.

- [Before trusting a result](#before-trusting-a-result)
- [Finding the cause of a hang](#finding-the-cause-of-a-hang)
- [Pictures](#pictures)
- [Sound](#sound)
- [Browser](#browser)
- [Trying a build on a phone](#trying-a-build-on-a-phone)
- [Deterministic simulations](#deterministic-simulations)
- [Timing tests](#timing-tests)
- [Measuring speed](#measuring-speed)
- [Save transfer by sound](#save-transfer-by-sound)

## Before trusting a result

- **Know which binary ran.** A test runner may launch an executable built earlier. Rebuild the headless target after changing C++ or version macros. The same goes for end-to-end tests that run on a packaged page.
- **A build started before the last edit to a source list** can omit a file or link stale objects. Build again before blaming the linker.
- **See the regression test fail** on the old code, then restore the fix. It often shows that the test checks something else.
- **Look for evidence that separates two explanations** before naming a cause: two machines with different display scaling, the import table of the executable, the same test on another OS. Several plausible explanations turned out to be wrong.
- **Column names and units in a data table are guesses.** Check them against the code that reads them or a real file: some "integers" were hundredths.
- **Say how far it was checked**: it builds, it starts, a script reached this screen, a person played it. "Works" alone hides the difference; one journal had to correct "plays start to finish".
- **Compare with the original, not with yourself.** Screenshots checked against earlier ones only prove that nothing changed: see [clean-room.md](knowledge/clean-room.md#proving-that-it-looks-the-same).
- **Changing content is changing input.** After any data change run the whole suite, not only the tests for that data.
- Small synthetic files built in memory let parsers and synthesizers be tested in CI with no game data. Tests on local game files skip with a message.
- For anything that starts a game, use three separate starting points: no data, data already imported, data included in the build. Check also that a second Play does not start a second runtime.
- Public and AOT builds are different programs. Test the front end with the interpreter-only build; the AOT path needs its own run.

- **Know which graphics path ran.** Over Remote Desktop, or in a virtual machine, Windows may offer only OpenGL 1.1. The game then silently uses its software renderer, and a green start says nothing about what players see. Print the renderer in use, and try the package on a computer with a graphics card.

## Finding the cause of a hang

Mostly learned from others' PSP ports (see [psp-bring-up.md](knowledge/psp-bring-up.md)); it applies to any program that runs code you did not write.

- List what every thread waits for, then look for who should wake it.
- **The last function entered is not where it is stuck.** It may have returned long ago. Count backward jumps too: a loop with no calls is invisible to a counter of function calls.
- Use a watchdog on real time. One that counts calls never fires in such a loop.
- **"Slow" may be "dropped".** Count how often each system call runs: a game at full speed with lost frames looks like a slow one.
- Check the tool before the theory: is the list cut at 40 lines, is the newest line first or last, does the breakpoint work on that address?
- Read values from the code or memory, never assume them.
- Write down discarded theories with the measurement that excluded them, and **review them after fixing a deeper bug**: a test done on a broken base proves nothing.
- If five steps of reasoning gave no result, stop reasoning and measure one thing directly.

## Pictures

- **Best:** a small program or option linked to the core drives ticks and input, then writes the framebuffer as PPM or PNG. No window, exact pixels. Run it from the repository root if asset paths are relative.
- Use the same thing to look at the game's own "How to play" screens before deciding which buttons each scene needs. It beats inferring them from code.
- Smoke test of a GUI executable on Windows: `SDL_VIDEODRIVER=offscreen` with `Start-Process -WindowStyle Hidden -Wait -PassThru`, then read `ExitCode`.
- On any system, `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy` with an option such as `--max-frames 10` proves that the program starts and ends.
- For a long run, save a picture every N frames and join them in one sheet: it shows where a script went wrong.
- A desktop screenshot (`CopyFromScreen`) fails in a non-interactive session.
- SVG or banner to PNG: `msedge --headless=new --screenshot=out.png --window-size=W,H file:///...svg`.

## Sound

Do not diagnose crackling by ear. In headless mode write the mixed output to a WAV, then count runs of **32 or more zero samples** and how often they come.

A gap at every frame, with slow audio, means that each block is scheduled at `max(now, next_sample)`: whenever the callback has moved slightly past `next_sample`, a hole is inserted (about 5 ms per frame in hell2k, playing at about 70% speed). Anchor active streams to the mixer's read cursor and move forward only on a real underrun.

## Browser

Node's built-in `WebSocket` and the Chrome DevTools Protocol can drive headless Edge or Chromium with no npm packages. Playwright is fine too, if the project already has it.

**Check every time:** no `pageerror` and no `console.error`; WebAssembly loads; keyboard works; a second visit reads from storage with **zero network requests** for what was cached.

| Symptom | Cause and fix |
| --- | --- |
| State read after a reload is the old one | `Page.reload` can resolve before the page unloads. Go to `about:blank` first, or wait for `Page.loadEventFired` |
| Second press of the same key is ignored | Key up and down in the same frame. Wait 60–80 ms between them |
| State is empty right after `callMain` | With IDBFS, initialisation ends later. Have the runtime call back when ready |
| New HTML, old CSS or JS | An older service worker answers. A query string does not help: use a new port, which is a new origin |
| Keys or menus behave oddly | A previous run left custom keys in storage. Use an isolated profile or origin |
| `EPERM` deleting the profile on Windows | The browser still holds locks after `taskkill`. Wait about 600 ms |
| An optional click hangs for minutes | `.click().catch(...)` on a disabled element waits until the test's timeout. Make the state deterministic |
| Scripted player hangs | It answers one kind of prompt only. Handle every kind, and bound every loop |

- **A packed page hides loading errors.** Joining everything in one file changes the order, so a variable used before its declaration works there and leaves the development page empty. Open both in the tests.
- Wait for CSS transitions to end before measuring colours or contrast.
- To locate an error in a packed page, build it without minification and print `e.stack`.
- `playwright test -g "<text>"` matches any part of a title: a short text can start almost the whole suite.
- If the test runner hides `console.log`, write to a file whose path comes from an environment variable.
- Drive a game through a hook on `window` (`step(n)`, `press(key)`, `state`) inside one `evaluate`: far faster than real time.
- To read a generated page: `msedge --headless=new --virtual-time-budget=5000 --dump-dom http://127.0.0.1:PORT/`.
- **Full screen needs a human gesture.** Automating it wasted more than 20 minutes. Give the user a build to try; `-sSINGLE_FILE=1` makes one HTML file that opens with a double click, if the build has no threads.
- Test a 320 px **touch** viewport. A narrow desktop window does not trigger the `pointer` and `hover` media queries.
- When a list in the interface grows, assert that the last button is still inside the screen.
- Evidence screenshots are rewritten at every run: restore those the change does not concern.

## Trying a build on a phone

Threads, AudioWorklet and storage features need HTTPS outside `localhost`. Use a development server with a certificate or an HTTPS tunnel to a local server that already works. A tunnel makes the build reachable by anyone with the address: use the public build only, ask the owner first, and close it afterwards.

With ngrok:
- its address and target are at `http://127.0.0.1:4040/api/tunnels` (4041 if 4040 is taken);
- scripts skip the warning page with the header `ngrok-skip-browser-warning: 1`;
- on a 502, first check the local server: `curl.exe -I http://127.0.0.1:<port>/`.

**A 200 answer can be an older build.** Download the `.wasm` and compare its hash with the local file; check that it is served as `application/wasm`. Do not replace the site folder while a download is in progress: on Windows the open file can leave it half deleted.

Try Chrome and Firefox on Android before blaming the C++ code: Firefox was clearly slower at compiling generated WebAssembly and in audio latency.

## Deterministic simulations

- **`std::sin` and `std::cos` differ between C libraries.** The same physics test passed with MinGW and macOS and failed with glibc. If replays or two devices must agree, use your own trigonometry or fixed point.
- **Nearly equal scores can sort differently** on another OS. Add an explicit tie rule; a threshold of `1e-9` fixed one case.
- Re-run a fix on the platform where the test failed. A pass on Windows does not clear a macOS failure.
- **Input between ticks:** a press and release can both arrive before the next tick. Keep "was pressed" until a tick reads it, separately from "is held", and handle the loss of pointer capture. When several ticks run in one frame to catch up, give a press to the first only, or a switch turns on and off again.
- **Computer players:** observe at the pace of the difficulty level, but steer towards the last goal at every tick. Holding a direction between observations overshoots and oscillates.
- **A pinned hash changed after a data change.** Before accepting it, prove that only content moved: dump the logs of seeds 1–20 without the hash fields, on the old and the new data, and compare them. Then update the constant and note why.
- Simulations that share a mutable object between runs give false results. Copy the input each time.

## Timing tests

Another build or server on the machine makes them fail. Check the load, and run the file alone, before calling it a regression. Keep timed tests in their own group, after the others and without parallelism, with one explicit warm-up call: a "cold" measurement depends on what ran before it.

## Measuring speed

- Name the devices: one ordinary phone and one ordinary computer. A fast PC proves nothing.
- Measure the 95th percentile of the frame time, not the average: 16.7 ms means 60 FPS almost always. Note scene, resolution and browser next to the number.
- Set limits early and test what a machine can count: draw calls, triangles, size of the download. In one web game joining the still objects took 465 draw calls down to 49.
- When nothing moves, draw less often (30 times a second or fewer). The FPS counter should say "at rest", or it looks like a problem.
- Close other copies of the game first. "It lags" was once two running together.

## Save transfer by sound

For projects that send a save between devices through speaker and microphone, as smashset-forever does.

- Test on the real speaker and microphone, in both directions. Remote Desktop may play the sound but drop the useful frequencies, and a virtual machine may have no microphone.
- Measure instead of retrying: play the modem's two tones separately and show the level of each. On one device the higher tone was harder to receive even at full volume. A loud voice proves only that the microphone works.
- Keep signal tests apart from physical ones: weak samples in chunks, joining halfway through a repeated signal, largest frame.
- To simulate echo and clock drift, add the delayed copy first, then resample the sum. Resampling only the direct sound makes the echo's delay drift, which is not real.
