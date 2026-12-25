# Android

*Last reviewed: 2026-12-26.*

Same C++ core and SDL3 as desktop, built by Gradle through the root `CMakeLists.txt`. Everything works from the command line, without Android Studio.

- [Which project to follow](#which-project-to-follow)
- [Setup](#setup)
- [Launcher and app behaviour](#launcher-and-app-behaviour)
- [Touch controls](#touch-controls)
- [Files, saves and backup](#files-saves-and-backup)
- [Signing](#signing)
- [Before the first public APK](#before-the-first-public-apk)
- [Traps](#traps)

## Which project to follow

Each project is ahead in a different area. Check their current code before copying: versions below age quickly.

| Topic | Follow | Where |
| --- | --- | --- |
| Gradle, signing, CI, APK names, toolchain guide | [smashset-forever](https://github.com/VFansss/smashset-forever) | `android/README.md`, `android/app/build.gradle.kts`, `.github/actions/setup-android/`, Android functions in `build.py` |
| Backup rules, translations, code shrinking | smashset-forever | `android/app/src/main/res/`, `proguard-rules.pro` |
| Launcher, settings, save summary, matching the web theme | [hell2k](https://github.com/VFansss/hell2k) | `LauncherActivity.java`, `PortalPalette.java` |
| Console touch controls, screens drawn over the game, device sync | hell2k | `TouchOverlayView.java`, `GameActivity.java`, `MemoryCardView.java` |
| Touching the picture of a game made for buttons, H.264 movies, a JIT with one translator for web and ARM64 | [bomb2k5](https://github.com/VFansss/bomb2k5) (branch `feature/bring-up` until its first release) | `src/game/*_touch.cpp`, `src/app/android_movie_decoder.cpp`, `src/jit/` |

Kotlin or Java is a project choice: smashset-forever uses the first, hell2k the second. Android Gradle Plugin 9 compiles Kotlin with no extra plugin.

## Setup

- Commit the Gradle wrapper. Pin NDK, CMake, compile SDK and SDL, and take SDL's Java files from exactly the same SDL release as the native library.
- Minimum Android 10 (API 29) in both projects.
- Gradle needs its own JDK (21 today). `build.py` looks for it, so the system `JAVA_HOME` can point elsewhere, for example to the newer one Ghidra wants.
- `versionName` and `versionCode` come from `VERSION` (`major * 10000 + minor * 100 + patch`). Minor and patch must stay below 100.
- Two commands, `build android-debug` and `build android-release`. Debug builds use the `.debug` application ID, so they install next to the public app.
- `build android-debug --abis arm64-v8a,x86_64` chooses the processors; `build.py` passes them to Gradle's `abiFilters` and makes the file name from them.
- Iterate with one ABI: `arm64-v8a` for phones, `x86_64` for the emulator. Put the ABI in the APK name, so an emulator build is not sent to a phone by mistake.
- **One processor or universal?** A universal APK holds the native code for several, normally `arm64-v8a` and `x86_64`, plus `armeabi-v7a` if 32-bit phones matter. Its name says `android-universal`, and the release notes list what is inside. It runs on more devices and nobody picks the wrong file, but native code is compiled and downloaded once per processor. Publish `arm64-v8a` alone when the project depends on an ARM64 JIT, as hell2k does: elsewhere it would be slow. Test each processor you include. An APK holds native code only for the processors it was built for: "Android" alone does not mean it runs on all of them. Nearly all phones are ARM64; `x86_64` serves the emulator and a few Chromebooks.
- Keep native libraries uncompressed (`useLegacyPackaging = false`), needed by devices with 16 KB memory pages.
- Run lint in release builds and let errors stop them.

SDL loads `libmain.so`, so the CMake target needs `OUTPUT_NAME main` on Android. With SDL linked statically, override `getLibraries()` to return only `main`.

**Installing the SDK without Android Studio.** Unzip `commandlinetools-*_latest.zip` into `<sdk>/cmdline-tools/latest/`; no administrator rights needed. With `sdkmanager` 23 or later package names use `/` (`platforms/android-36`): the old `;` form **installs nothing and still reports success**, so look inside the SDK folder afterwards. Once licenses are accepted, the Gradle plugin downloads missing NDK, CMake and platform by itself, on CI too.

**Cost, measured on smashset-forever:** SDK, NDK, emulator and one image take about 7 GB. A first build takes 4–10 minutes per ABI, a changed C++ file 25–45 seconds. Each ABI and each of debug and release has its own cache, so switching means a full rebuild. These caches are never cleaned: in hell2k `android/app/.cxx` and `android/app/build` had grown to 5.5 GB, and were 0.2 GB after one clean build. Both can be deleted at any time.

**Emulator on Windows** needs the *Windows Hypervisor Platform* feature, which takes administrator rights and a restart. Check without them: `Get-CimInstance Win32_OptionalFeature | ? Name -eq HypervisorPlatform` (`InstallState` 2 means off). Ask the owner on the first day, or plan on a real phone. On a small disk set `disk.dataPartition.size=2G` in the emulator's `config.ini`, or it stops with "Not enough space to create userdata partition".

**Emulator inside a virtual machine.** `emulator -accel-check` answers "Virtualization extension is not supported": the machine has no nested virtualisation, and turning on Windows Hypervisor Platform cannot help. Software emulation works, slowly, and proves function but never speed: emulator **32.1.15** (37.3.10 crashes when the processor starts), `ANDROID_I_WANT_MY_TCG=yes`, `-accel off`, `-feature -HostComposition,-Vulkan`, `-qemu -cpu android64,-pclmulqdq,-aes`, and the start animation left on. Android 10 x86_64 started in two minutes, and one game took four more to reach its title. The owner stopped it: not worth it when a real phone is near. Cheaper ways, without an emulator:

| To check | How |
| --- | --- |
| How a screen looks | Robolectric 4.16 with `GraphicsMode.NATIVE` draws an activity to a PNG on a plain JVM, in about 90 s. Keep it in a project of its own, outside the repository |
| Java code without a screen, such as sync | Run the real classes on a desktop JVM with small stand-ins for `android.util.Base64`, `Build`, `Context`, `ContextWrapper`, `SharedPreferences`, and JSON from `com.vaadin.external.google:android-json`. It does not prove Android's own TLS |
| Touch | Send the same SDL touch events in the desktop program |
| Speed, sound, real gestures | Only a real phone. Copy each APK where the owner picks it up, always with the same name, and add a debug mode that opens every level |

**SDL3 settings that matter:**

| Need | How |
| --- | --- |
| Start the game again after leaving it, in the same process | `SDL_HINT_ANDROID_ALLOW_RECREATE_ACTIVITY` = `1`. By default SDL calls `System.exit(0)` the second time |
| A touch is not also a mouse click | `SDL_HINT_TOUCH_MOUSE_EVENTS` = `0` |
| The system Back button reaches the game | `SDL_HINT_ANDROID_TRAP_BACK_BUTTON` = `1`, received as `SDL_SCANCODE_AC_BACK` |
| Know that the player chose Exit in the game | Override `finish()` and check `mSDLMainFinished` |
| Read `std::cout` with `adb logcat` | A small `std::streambuf` that calls `__android_log_write` |
| Avoid a jump after a pause | Reset the fixed-step accumulator on `SDL_EVENT_DID_ENTER_FOREGROUND` |

`SDL_GetPrefPath` ignores the organisation and application names on Android and returns the private files folder.

**Files generated during the build**, such as licenses or shared settings to include in the APK, are added with `androidComponents.onVariants { variant.sources.assets?.addGeneratedSourceDirectory(...) }`. Passing a Gradle provider to `assets.srcDir(...)` fails with Android Gradle Plugin 9.

## Launcher and app behaviour

1. **First run**: say that the player's own copy is needed, open the system file picker, validate, copy into app storage. No storage permission.
2. **Later runs** go straight to the game.
3. **Leaving the game** opens the launcher: Play, change file, settings, saves.

- Import into a temporary file or folder and swap it in only after validation, so a wrong file never breaks a working installation. Copy off the main thread and show progress.
- If the game data has disappeared, return to the launcher instead of starting without it.
- Restart the game process or session after importing another copy or a save.
- The launcher uses the web page's colours, names and order of blocks, and settings with the same groups: see [web-portal.md](web-portal.md#from-top-to-bottom).
- Saves can be managed before the game data is imported.
- Use dynamic shortcuts, not static ones: those contain a fixed package name and break with the `.debug` ID.
- Give switches explicit graphics and sizes in `dp`, with title and description in a column that can wrap: the system ones were almost invisible in hell2k at 120% text size. Test with large text and dark mode.

## Touch controls

- Hide them while a gamepad or keyboard is used, bring them back on the next touch, as smashset-forever does. hell2k has a simpler rule that also works: hidden as long as a gamepad is connected. On a handheld with built-in controls they then never appear, so the menu button must stay visible.
- On wide screens put them in the empty bands beside the picture: do the letterbox yourself instead of using `SDL_SetRenderLogicalPresentation`, and multiply touch coordinates by `SDL_GetRenderOutputSize`. Avoid the screen edges used by system gestures; in portrait keep clear of the navigation bar.
- Opening the menu or going back needs a short hold with visible progress (500 ms in smashset-forever, 650 in hell2k; a full second felt broken), so a swipe never triggers it. Write "HOLD" on it: without the word, it was taken for a bug. If the game has its own Exit, prefer that to a hidden gesture.
- Share one control map with the web build (`config/controls.json`). hell2k changes the visible buttons with the part of the game being played: always keep a way out, such as the cancel button. In bomb2k5 the owner edits that file part by part.
- Where the picture itself can be touched, read the finger from the game's memory instead of adding buttons: see [running-game.md](running-game.md#touch-for-a-game-made-for-buttons).
- A gamepad behaves as it does on desktop and web. A layout "native to Android" was tried and rejected.
- When touch and gamepad are merged into one input, touch must not force mode flags. It silently disabled part of the real gamepad once.
- Keep touch logic in a class with no Android code that receives the time as a value: holds and drags can then be tested on the desktop.

## Files, saves and backup

- Game data and saves go in **separate folders** of private app storage, with saves flushed whenever the app goes to the background.
- **Exclude game data from Android backup**, in both `backup_rules.xml` (Android 10 and 11) and `data_extraction_rules.xml` (12 and later). Cloud backup has a 25 MB limit per app: one disc image exceeds it, and then **the saves are not backed up either**.
- Exclude debug saves too.
- **Let players reach their saves from any file manager** with a `DocumentsProvider`: the save folder appears in Android's file picker, beside Downloads. It takes about 200 lines of Java and a manifest entry, with no library and no permission to ask for. Example: hell2k's `SaveDocumentsProvider.java` and `SavePaths.java`. Tried by the owner on a Retroid Pocket 6 (2026-12-24).
  - Show only the saves, never the game files.
  - The document IDs come from other apps: follow `..` and links, then refuse whatever is outside the save folder. Keep that check in a class without Android code and test it on a plain JDK.
  - Require `android.permission.MANAGE_DOCUMENTS`, and build the authority from the application ID, or the debug app cannot be installed next to the public one.
  - Copying a file over one with the same name creates `SAVE (1).BIN`, which the game ignores. Tell players to delete the old one first, with the game closed.

## Signing

All public APKs must be signed with the same release key, or users cannot update without uninstalling and losing saves. Never publish a debug-signed APK as a release: CI machines generate a new debug key, and the `.debug` ID makes it a different app from the future release.

- The keystore never enters git. The owner keeps an offline backup; losing it cannot be undone.
- Gradle reads four values from environment variables prefixed with the project name: keystore path, store password, key alias, key password.
- **To sign on the owner's computer**, `build android-release` reads them from `~/.<project>-signing/signing.properties`, beside the key, and passes them to Gradle as environment variables, only for that build. hell2k's `signing_values()` does it. The owner can then try the real APK before the release: it has the same key as the one from CI, so either can update the other, but the files are not identical byte for byte. Players still get the one from CI.
- Where not to put them: `android/gradle.properties` is in git; `~/.gradle/gradle.properties` is read by every Gradle project of that user, including downloaded ones; a command line is visible to other programs. Error messages name the missing value and never print one.
- Without the file and the variables the APK is built anyway, with `-unsigned` in its name.
- **The private APK (with the game inside) uses the same key when there is one**, otherwise the debug key, so it can always be installed. With the release key it is the same app as the public one: either installs over the other and the saves stay. With the debug key it is a separate app with its own saves.
- CI gets them from repository secrets, with the keystore as base64. Decode to the runner's temporary folder and delete it afterwards, even if the build fails.
- Missing secrets fail the release job. The release job refuses unsigned APKs.
- Upload a secret without printing it and without a final new line, which would corrupt it: `printf %s "$PW" | gh secret set NAME --repo <owner>/<repo>`, and `tr -d '\r\n' < key.b64 | gh secret set NAME ...` for the keystore. Secrets cannot be read back.

The owner creates the key and sets the secrets. Do not ask for passwords in chat. Set this up **before the first public APK**: changing key later costs users their saves.

Before upload, run `build.py check legal <apk>`.

## Before the first public APK

Do not publish until every line is checked. hell2k reached its 1.0.0 preparation with the first four wrong, and nothing looked broken.

- [ ] The release workflow runs `assembleRelease`, never `assembleDebug`, and has been run by hand at least once **through to the APK**.
- [ ] The APK is signed with the owner's key: `apksigner verify --print-certs` shows its certificate, not "Android Debug". Its application ID has no `.debug`.
- [ ] Game data is excluded in both backup files, and a test compares the excluded names with the folders used in the code.
- [ ] `*.jks` and `*.keystore` are in `.gitignore`.
- [ ] The keystore and passwords have an offline backup.
- [ ] A tag without signing secrets fails. A manual run may build an unsigned APK for inspection.
- [ ] Licenses are inside the APK, and `check legal` passes on it.
- [ ] `aapt dump badging <apk>` shows the right `versionName`, `versionCode` and ABIs. The build log can be right while the APK is not.
- [ ] It works with 16 KB memory pages: NDK 28 or later, then `zipalign -c -P 16 -v 4 <apk>`.
- [ ] For an update of a published app: the SHA-256 of `apksigner verify --print-certs`, the package name and a higher `versionCode` compared with the APK downloaded from the last release. After changing a server address, search the `.dex` files for the new and the old one.
- [ ] The application ID is the final one: it cannot change after the first public APK. If the project is to be renamed, do it before.
- [ ] Installed on a real phone, then **updated** with a newer build signed with the same key: saves are still there.

In an existing project, check these first when asked to review Android.

## Traps

| Symptom | Cause and fix |
| --- | --- |
| "You cannot add Provider instances to the Android SourceSet API" | See generated files under [Setup](#setup) |
| Debug build runs at 1 FPS | Native code at `-O0`. Optimise the native part of debug builds too |
| Release crashes, debug works | Code shrinking removed Java methods that SDL calls from C++. Use SDL's own ProGuard rules |
| App shows an old version after a bump | Gradle's configuration cache did not track the version file. Read it with `providers.fileContents(file).asText.get()` |
| Crash after closing a screen opened over the game | A second activity destroyed the SDL surface and GL context. Draw overlays inside the game activity |
| Overlay ignores keyboard or gamepad | SDL keeps the focus. While the overlay is open, call `setFocusable(false)` on the SDL surface, pause the native loop, and send keys through `getWindow().superDispatchKeyEvent(event)` |
| Crash on Back or Cancel | Network call on the main thread. Closing a socket also counts |
| Stutter on 90/120 Hz screens | Frame limiter and vsync both waiting. Use one: with the game's own limiter, `SDL_GL_SetSwapInterval(0)` |
| Dozens of lint errors in SDL's own Java | Exclude `src/main/java/org/libsdl/app/**` in `lint.xml`, so lint still stops errors in your code |
| Opening a Japanese ZIP throws | Java expects UTF-8 names. Open it with the right character set, or `ISO_8859_1` if only ASCII names matter |
| CI clones SDL once per ABI | Share the `FetchContent` sources through a common folder. ccache works too: set `CMAKE_C_COMPILER_LAUNCHER` and `CMAKE_CXX_COMPILER_LAUNCHER` before Gradle starts |
| Slow after a fresh checkout | Local generated code missing, so it fell back to the interpreter |
| Movies play in the emulator and are skipped on a real phone | The code accepted only the MediaCodec colour formats 19 and 21. A phone may answer "flexible" (`0x7F420888`) or a number of its maker, and the emulator says 19. Read `image-data` (struct `MediaImage2`: planes, offsets, column and row steps) from `AMediaCodec_getBufferFormat(codec, index)`, available from API 28, and guess from the number only without it. Waiting for a free input buffer also went from 20 to 60 tries of 5 ms. Confirmed on a phone: bomb2k5's `src/app/movie_layout.hpp` |
