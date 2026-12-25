# BSS Macro

A lightweight Bee Swarm Simulator keyboard macro with a desktop runner and a mobile-friendly remote control page.

## What it does
- Runs simple field movement patterns: rectangle, zigzag, or forward/back.
- Configurable movement durations and optional periodic jumping.
- Start, pause/resume, and stop controls.
- F8 emergency stop on the desktop.
- Mobile web remote for controlling the desktop runner over the same trusted Wi-Fi network.

## Windows setup
1. Install Python 3.11 or newer.
2. Open a terminal in this repository.
3. Run `py -m pip install -r requirements.txt`.
4. Run `py main.py`.
5. Open Bee Swarm Simulator and focus the game window before pressing Start.

## Mobile remote
1. Start the macro app on the Windows PC.
2. On the PC, open Command Prompt and run `ipconfig`.
3. Find the PC's IPv4 address on your Wi-Fi adapter.
4. On your phone, while connected to the same Wi-Fi, open `http://PC-IP:8765` (replace PC-IP with that address).
5. Use the phone page to configure, start, pause, or stop the macro running on the PC.

The mobile page is a remote control, not a native Android/iOS automation app. A normal mobile browser cannot control Roblox inside another phone app. Keep the remote on a trusted private network; anyone on that network who can reach the port may be able to control the macro.

## Important limitations
This is a basic timed keyboard macro, not a full Natro Macro replacement. It does not detect fields, pollen, backpack capacity, hive location, quests, or token drops, and it does not automatically return to the hive or convert pollen. Timed movement varies with game settings, camera orientation, terrain, and character speed. Test with short durations and keep the game window focused.

The macro sends ordinary keyboard input only. It does not read or modify Roblox memory, bypass anti-cheat, or interact with other players' accounts.

## License
GPL-3.0; see [LICENSE.md](LICENSE.md). This rewrite does not claim to contain Natro Macro source code.
