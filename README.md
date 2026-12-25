# BSS Macro

An independent Bee Swarm Simulator automation project inspired by the feature set of Natro Macro.

## License and attribution

This project is intended to remain GPL-3.0 compatible. Natro Macro is published by NatroTeam under GPL-3.0: https://github.com/NatroTeam/NatroMacro. This repository currently contains an independently written starter implementation, not a copied Natro source tree. Any upstream code incorporated later must retain its copyright notices and be identified.

## Current status

Early Windows prototype: desktop control panel and configurable visual token-template matching. It is not yet a complete Natro replacement. Detection accuracy depends on templates and screen setup.

## Setup (Windows)

1. Install Python 3.11 or newer.
2. Run `py -m pip install -r requirements.txt`.
3. Put tightly cropped PNG token images in `token_templates/`, one per token type.
4. Run `py main.py`.

Use **Preview scan** first. Adjust confidence and verify detections before enabling any future pickup actions. F8 starts/stops scanning; F9 pauses/resumes.

## Token detection

The prototype captures the desktop with MSS and uses OpenCV normalized template matching. It logs token name, confidence, and screen coordinates. A detection does not prove that a token is reachable; movement and pickup automation still need calibration against the live game.

## Limitations

- No zero-error guarantee: effects, camera angle, UI scale, and overlapping objects can cause false positives or missed detections.
- This first commit is detection-only; it does not yet move the character or pick up tokens.
- Do not use it to bypass game security or interfere with other players.
