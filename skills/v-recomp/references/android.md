# Android

Same C++ core and SDL3 as desktop, built by Gradle through the root `CMakeLists.txt`. Buildable from the command line, without Android Studio.

## Setup

- Commit the Gradle wrapper. Pin NDK, CMake, compile SDK and SDL version, and take SDL's Java files from exactly the same SDL release as the native library.
- `versionName` and `versionCode` come from `VERSION`.
- Iterate with one ABI (`arm64-v8a` for phones, `x86_64` for the emulator).
- `build.py` finds the SDK and a compatible JDK.

SDL loads `libmain.so`, so the CMake target needs `OUTPUT_NAME main` on Android.

## Traps

| Symptom | Cause and fix |
| --- | --- |
| Debug build runs at 1 FPS | Native code at `-O0`. Optimise the native part of debug builds too |
| Crash after closing a screen opened over the game | A second activity destroyed the SDL surface and GL context. Draw overlays inside the game activity |
| Crash on Back or Cancel | Network call on the main thread. Closing a socket also counts |
| Stutter on 90/120 Hz screens | Frame limiter and vsync both waiting. Use one |
| Slow after a fresh checkout | Local generated code missing, so it fell back to the interpreter |

## App behaviour

- First run: explain that the player's own copy is needed, open the system file picker, validate, copy to app storage. No broad storage permission.
- Later runs go straight to the game, with a way back to change the file and settings.
- Flush saves when the app goes to the background.
- Touch controls hide while a gamepad is in use, share the mapping in `config/`, and avoid screen edges used by system gestures.
- Exclude the game file from Android backup.
- Test with large font scaling and with system dark mode.

## Signing

All public APKs must be signed with the same release key, or users cannot update without uninstalling and losing saves. Never publish a debug-signed APK as a release: CI machines generate a new debug key.

- The keystore never enters git. The owner keeps an offline backup; losing it cannot be undone.
- CI reads it from repository secrets: base64 keystore, store password, alias, key password. Decode to the runner's temporary folder and delete it afterwards.
- Missing secrets fail the release job.

The owner creates the key and sets the secrets. Do not ask for passwords in chat.

Before upload, run `build.py publish-check <apk>`. Reference implementation: smashset-forever's `android/` and `release.yml`.
