# Testing and debugging without a person at the screen

*Last reviewed: 2026-12-26.*

An agent cannot see the window or hear the sound, so every project needs ways to turn a picture, a sound or a browser session into something it can read. Everything here was used in a real project unless it says otherwise.

- [Before trusting a result](#before-trusting-a-result)
- [Computers without a graphics card or sound](#computers-without-a-graphics-card-or-sound)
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
- **See the regression test fail** on the old code, then restore the fix. It often shows that the test checks something else. In a test that compares two programs, plant a bug on purpose now and then: a comparison that finds nothing proves something only if it can find something.
- **Check the whole chain, not the module.** Unit tests of a touch stick passed while the game ignored it: the function that hands the input over copied only the buttons. In another project the "skip intro" option reached the runtime, and the loop that uses it existed only in the other platform's program. Compare the platforms' programs, not only the shared code, and see the effect once in the real thing.
- **Begin at least one test where a new player begins.** Scripts start with the steps their author knows, and hide what is missing before them.
- **Test at the frame rate players use.** Code that waited for an animation worked at 30 pictures a second and never saw it at 60.
- **Know what the test program lacks.** One without a movie decoder gave a false answer to "does Start skip the movies?".
- **A check that skips cases must not end with a general OK.** `all([])` is true, and a `continue` before the checks hides whole files. Print what was skipped, and fail when the list of checks is empty.
- **A silent fallback turns a fault into a feature.** Movies that failed one after the other looked like a "skip intro" option. Write on the screen why something was skipped: a tester with a phone has no log. When the user describes something that does not exist, find out what they are really seeing.
- **Pretended services must remember.** A fake `persisted()` that always said "no", even after `persist()` had said "yes", made correct code fail.
- **Try the finished package, not the working copy.** In one project it ran at 68–95% of the speed, with 74 sound gaps in 100 seconds, and nobody had noticed.
- **Look for evidence that separates two explanations** before naming a cause: two machines with different display scaling, the import table of the executable, the same test on another OS. Several plausible explanations turned out to be wrong.
- **Column names and units in a data table are guesses.** Check them against the code that reads them or a real file: some "integers" were hundredths.
- **Say how far it was checked**: it builds, it starts, a script reached this screen, a person played it. "Works" alone hides the difference; one journal had to correct "plays start to finish".
- **Compare with the original, not with yourself.** Screenshots checked against earlier ones only prove that nothing changed: see [clean-room.md](knowledge/clean-room.md#proving-that-it-looks-the-same).
- **Changing content is changing input.** After any data change run the whole suite, not only the tests for that data.
- Small synthetic files built in memory let parsers and synthesizers be tested in CI with no game data. Tests on local game files skip with a message.
- For anything that starts a game, use three separate starting points: no data, data already imported, data included in the build. Check also that a second Play does not start a second runtime.
- Public and AOT builds are different programs. Test the front end with the interpreter-only build; the AOT path needs its own run.

## Computers without a graphics card or sound

Virtual machines and Remote Desktop, where agents often work. **Print the renderer in use**: the game may silently draw in software, and a green start then says nothing about what players see. Try the package on a computer with a graphics card before a release.

| Symptom | Cause and fix |
| --- | --- |
| The window opens, then drawing fails | Windows offers only OpenGL 1.1 there, and creating the context can still succeed. Check that a modern function such as `glGenVertexArrays` exists. A good order: OpenGL 3.3, OpenGL ES 3 through ANGLE, software |
| The GPU renderer cannot be tried | ANGLE runs on Direct3D's software device. Chromium's does not export the standard `egl*` functions, so SDL cannot use it; Firefox's does. Put its `libEGL.dll`, `libGLESv2.dll`, `mozglue.dll` and the VC runtime DLLs beside the program, in an ignored folder. For local tests only: do not redistribute them |
| Black screenshots at full speed | OpenGL ES refuses `glReadPixels` with `GL_RGB` and leaves the buffer untouched. Read `GL_RGBA`. A good frame rate says nothing about the picture |
| Speed in the browser changes from hour to hour | The browser emulates the graphics card: Chrome took 3.6 of 6 cores, and the page's own work went from 4 to 8–19 ms. Measure the processor part in Node, compare old and new by turns in the same session, and ignore absolute numbers |
| Scripted keys arrive in the wrong screen | The picture is too slow. Start automated runs at internal resolution x1: at x3 menus drew 5 pictures a second |
| The start screen never comes when several browsers run together | They starve each other, and it looks like a bug in the change. Two WebGL games at once at most, on 6 cores |
| "0 sound gaps" | Without a sound device the counter is always 0. Use `SDL_AUDIO_DRIVER=dummy` to test timing, and check that a device was open |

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
- On any system, `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy` with an option such as `--max-frames 10` proves that the program starts and ends. SDL3 calls them `SDL_VIDEO_DRIVER` and `SDL_AUDIO_DRIVER`, and still accepts these names.
- For a long run, save a picture every N frames and join them in one sheet: it shows where a script went wrong.
- A desktop screenshot (`CopyFromScreen`) fails in a non-interactive session.
- SVG or banner to PNG: `msedge --headless=new --disable-gpu --no-first-run --force-device-scale-factor=1 --hide-scrollbars --window-size=W,H --screenshot=out.png file:///...svg`. **Then look at the PNG**: in one banner a drawing covered the subtitle, and nothing in the XML showed it. Text in system fonts can also leave its box, because their width changes between computers.
- For driving a whole game by script, and making two runs equal, see [running-game.md](running-game.md#driving-the-game-from-a-script).

## Sound

Do not diagnose crackling by ear. In headless mode write the mixed output to a WAV, then count runs of **32 or more zero samples** and how often they come. On a running program do not wait for `SDL_GetAudioStreamQueued` to return 0, which hardly ever happens even while sound breaks: count a gap below about 2 ms.

**Crackling is not always a gap.** Music and effects added together can pass 16 bits. Count for each second the samples at the limit after the final mix. A limiter that looks ahead, lowers the volume by at most 1/1024 per sample and raises it by 1/8820 took one scene from about 250 cut samples a second to 2; lowering by 1/64 still flattened the peaks. Measured on two runs equal except for the mixer, not judged by ear.

A gap at every frame, with slow audio, means that each block is scheduled at `max(now, next_sample)`: whenever the callback has moved slightly past `next_sample`, a hole is inserted (about 5 ms per frame in hell2k, playing at about 70% speed). Anchor active streams to the mixer's read cursor and move forward only on a real underrun.

## Browser

Node's built-in `WebSocket` can drive headless browsers with no npm packages. Playwright is fine too, if the project already has it.

- **Edge or Chromium**, DevTools Protocol: `--headless=new --remote-debugging-port=N --user-data-dir=<new folder>`. Files are chosen with `DOM.setFileInputFiles`.
- **Firefox**, WebDriver BiDi: `--headless --no-remote --profile <new folder> --remote-debugging-port N`, with `user_pref("remote.active-protocols",1);` in `user.js`, then `ws://127.0.0.1:N/session`: `session.new`, `browsingContext.getTree`, `script.evaluate` with `userActivation:true`, `input.setFiles` (paths with backslashes on Windows), `script.addPreloadScript`.

Close every browser at the end of the test: a forgotten one distorted later measurements.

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
| `Executable doesn't exist at ...\ms-playwright\...` | Each Playwright wants its own browser revision, written in `playwright-core/browsers.json`. Without downloading: load the Playwright of another local project that matches what is installed, `createRequire('<project>/package.json')('playwright')` |
| Movies stay black only in tests | Playwright's Chromium has no H.264. Use `channel: "msedge"` |
| "Is it covered?" passes on a broken page | `document.elementFromPoint` skips elements with `pointer-events: none`. In the test set it to `auto` on the element first |
| A line is not on the page right after the action | The picture runs behind the simulation. Step frames until the page shows it, up to a limit (3,000), then check |
| Screenshots of a WebGL canvas are black | Wrap the page's own per-frame function and `drawImage` the canvas into a 2D one in the same task, with the renderer on the main thread. In headless Firefox the copy stayed empty: there count frames instead |
| The suite is killed at the time limit | Run it in parts. A test that timed out in a full run is repeated alone before calling it a failure |

- **A packed page hides loading errors.** Joining everything in one file changes the order, so a variable used before its declaration works there and leaves the development page empty. Open both in the tests.
- Wait for CSS transitions to end before measuring colours or contrast.
- To locate an error in a packed page, build it without minification and print `e.stack`.
- `playwright test -g "<text>"` matches any part of a title: a short text can start almost the whole suite.
- If the test runner hides `console.log`, write to a file whose path comes from an environment variable.
- Drive a game through a hook on `window` (`step(n)`, `press(key)`, `state`) inside one `evaluate`: far faster than real time.
- To read a generated page: `msedge --headless=new --virtual-time-budget=5000 --dump-dom http://127.0.0.1:PORT/`.
- **Full screen needs a human gesture.** Automating it wasted more than 20 minutes, and headless Edge never entered it from a scripted click. Before blaming a change, run the same script with that change replaced by an empty function. Give the user a build to try; `-sSINGLE_FILE=1` makes one HTML file that opens with a double click, if the build has no threads.
- Test a 320 px **touch** viewport. A narrow desktop window does not trigger the `pointer` and `hover` media queries.
- When a list in the interface grows, assert that the last button is still inside the screen.
- **Tests write screenshots to an ignored folder**, and only the ones worth keeping are copied into the repository. Written straight into a tracked folder they change at every run: in one project they were 157 of the 224 MB of its history. To measure yours: `git rev-list --objects --all | git cat-file --batch-check='%(objecttype) %(objectsize) %(rest)' | awk '$1=="blob"{s+=$2; if($3~/<folder>/)e+=$2} END{print s/1e6, e/1e6}'`.

### Testing what the page stores

- **Put invented data of "another site" beside yours** (`localStorage`, a database, an OPFS file, a cache) and check it at the end. It is the direct proof that the page touches only its own: see [shared browser storage](web-portal.md#shared-browser-storage).
- List what is stored with `indexedDB.databases()`, `Object.keys(localStorage)`, `navigator.storage.estimate()` and the entries of `navigator.storage.getDirectory()`.
- **The answer to `navigator.storage.persist()`**:
  - Firefox: preferences `dom.storageManager.prompt.testing` = true and `dom.storageManager.prompt.testing.allow` = true or false (`firefoxUserPrefs` in Playwright). Without them the promise never ends in headless mode, which is a good way to prove that nothing waits for it.
  - Chromium: a new profile answers "no" in silence. `Browser.grantPermissions` with `durableStorage` makes `persisted()` true from the start, so the page rightly asks 0 times: it does not test the request.
  - Count the calls by wrapping `StorageManager.prototype.persist` before the page's scripts: this proves "never while loading" and "once".
- **A large file copied to OPFS** has size 0, with a `<name>.crswap` beside it, until it is complete. 419 MB took 17 s alone and ran at about 4 MB/s while the game played: wait for the size, not for a fixed time. After a reload halfway the page must ask for the file again.

## Trying a build on a phone

Threads, AudioWorklet and storage features need HTTPS outside `localhost`. Use a development server with a certificate, such as Vite with one made on the spot (`run dev-lan` in hell2k and bomb2k5), or an HTTPS tunnel to a local server that already works. A tunnel makes the build reachable by anyone with the address: use the public build only, ask the owner first, and close it afterwards.

With ngrok:
- its address and target are at `http://127.0.0.1:4040/api/tunnels` (4041 if 4040 is taken);
- scripts skip the warning page with the header `ngrok-skip-browser-warning: 1`;
- on a 502, first check the local server: `curl.exe -I http://127.0.0.1:<port>/`.

**A 200 answer can be an older build.** Download the `.wasm` and compare its hash with the local file; check that it is served as `application/wasm`. Do not replace the site folder while a download is in progress: on Windows the open file can leave it half deleted.

Try Chrome and Firefox on Android before blaming the C++ code: Firefox was clearly slower at compiling generated WebAssembly and in audio latency.

## Deterministic simulations

- **`std::sin` and `std::cos` differ between C libraries.** The same physics test passed with MinGW and macOS and failed with glibc. If replays or two devices must agree, use your own trigonometry or fixed point.
- **ARM64 compilers join `a * b + c` into one instruction with one rounding**, so the last bit differs from x86. `-ffp-contract=off` for everything (GCC and Clang) removed 110 of them from one interpreter. Only the Mac of the CI had shown it.
- **Nearly equal scores can sort differently** on another OS. Add an explicit tie rule; a threshold of `1e-9` fixed one case.
- Re-run a fix on the platform where the test failed. A pass on Windows does not clear a macOS failure.
- **Input between ticks:** a press and release can both arrive before the next tick. Keep "was pressed" until a tick reads it, separately from "is held", and handle the loss of pointer capture. When several ticks run in one frame to catch up, give a press to the first only, or a switch turns on and off again.
- **Computer players:** observe at the pace of the difficulty level, but steer towards the last goal at every tick. Holding a direction between observations overshoots and oscillates.
- **A pinned hash changed after a data change.** Before accepting it, prove that only content moved: dump the logs of seeds 1–20 without the hash fields, on the old and the new data, and compare them. Or take the content change out and check that the old hash comes back. Then update the constant and note why.
- Simulations that share a mutable object between runs give false results. Copy the input each time.

## Timing tests

Another build or server on the machine makes them fail. Check the load, and run the file alone, before calling it a regression. Keep timed tests in their own group, after the others and without parallelism, with one explicit warm-up call: a "cold" measurement depends on what ran before it.

## Measuring speed

- Name the devices: one ordinary phone and one ordinary computer. A fast PC proves nothing.
- Measure the 95th percentile of the frame time, not the average: 16.7 ms means 60 FPS almost always. Note scene, resolution and browser next to the number.
- Set limits early and test what a machine can count: draw calls, triangles, size of the download. In one web game joining the still objects took 465 draw calls down to 49.
- **WebGL calls return at once** and are drawn later, so timing them gives almost zero. A slow graphics card shows only as longer pauses between two `requestAnimationFrame` calls.
- **A counter that only grows answers nothing.** To know whether a cache fills up, show the event itself: how many times it was emptied, or how much work fell back to the slow path in each frame. Look at it after a long run, because a test that starts from zero never fills it.
- When nothing moves, draw less often (30 times a second or fewer). The FPS counter should say "at rest", or it looks like a problem.
- Close other copies of the game first. "It lags" was once two running together.

## Save transfer by sound

For projects that send a save between devices through speaker and microphone, as smashset-forever does.

- Test on the real speaker and microphone, in both directions. Remote Desktop may play the sound but drop the useful frequencies, and a virtual machine may have no microphone.
- Measure instead of retrying: play the modem's two tones separately and show the level of each. On one device the higher tone was harder to receive even at full volume. A loud voice proves only that the microphone works.
- Keep signal tests apart from physical ones: weak samples in chunks, joining halfway through a repeated signal, largest frame.
- To simulate echo and clock drift, add the delayed copy first, then resample the sum. Resampling only the direct sound makes the echo's delay drift, which is not real.
