# BSS Macro

A cross-platform starter project with a Windows desktop macro and an Android APK build.

## Windows PC
1. Install Python 3.11 or newer.
2. Open a terminal in this repository.
3. Run `py -m pip install -r requirements.txt`.
4. Run `py main.py`.
5. Open Bee Swarm Simulator, focus the game, and use the desktop controls.

The Windows version currently supports timed rectangle, zigzag, and forward/back movement, optional periodic jumping, pause/resume, and stop. F8 is an emergency stop while the desktop window is focused.

## Android
The Android project is in `app/`. It builds a debug APK through GitHub Actions:
1. Open the repository's **Actions** tab.
2. Select **Build Android APK** and run it with **Run workflow**, or push a change under `app/`.
3. Open the completed run and download the `bss-macro-android-debug` artifact.
4. Extract the ZIP to get `app-debug.apk`, then install it on your Android device.
5. Open BSS Macro, enable its Accessibility service in Android Settings, return to the app, and start the macro. Open Roblox manually and enter the field first.

Android controls currently provide timed joystick gestures, three basic movement patterns, and an optional jump tap. Android accessibility gestures are device/game dependent and may not be accepted by Roblox on every phone. Grant Accessibility permission only if you understand and want the app to perform touch gestures.

## Important limitations
This is an early cross-platform prototype, not a full Natro Macro replacement. Neither version currently detects pollen or backpack capacity, recognizes tokens, selects fields automatically, or reliably navigates back to the hive and converts pollen. The Android version does not yet have screen recognition or automatic field/hive navigation. These require device-specific testing and reliable game-screen recognition; they are not claimed as working features.

Use at your own discretion and follow Roblox and game rules. The macro sends ordinary input/gestures; it does not read or modify Roblox memory or bypass anti-cheat.

## License
GPL-3.0; see [LICENSE.md](LICENSE.md).
