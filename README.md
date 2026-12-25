# BSS Macro

An independent Bee Swarm Simulator token-recognition project.

## Features
- OpenCV image-template matching for visible ability tokens.
- Adjustable confidence threshold.
- Per-token priority controls: 1 (Highest) through 5 (Lowest), plus Ignore.
- Priorities are saved locally in `token_priorities.json`.
- Preview scan, continuous scan, pause, and F8/F9 hotkeys.

## Setup (Windows)
1. Install Python 3.11 or newer.
2. Run `py -m pip install -r requirements.txt`.
3. Add tightly cropped PNG screenshots of ability tokens to `token_templates/`, one PNG per token type.
4. Run `py main.py`.
5. Set each token's priority in the Token priority panel and press **Save priorities**.
6. Press **Reload PNG templates** after adding new images.

See [TOKEN_CATALOG.md](TOKEN_CATALOG.md) for a starter checklist and priority details.

## How priorities work
Priority 1 detections appear first; 2–5 appear progressively later. Ignore skips that token template. This changes the order of detected results, not player movement or collection behavior.

## Current status and limitations
This is an early detection-only prototype, not a complete Natro replacement. It does not yet move the character or collect tokens. The token checklist is a starter list, not a guaranteed exhaustive or current database. Detection accuracy depends on image templates, camera angle, screen resolution, UI scale, and effects; zero-error detection cannot be guaranteed.

The Reddit ranking is a community opinion from March 2024, not an authoritative token database. Do not use this project to bypass game security or interfere with other players.

## License and attribution
This repository currently contains independently written starter code, not a copied Natro source tree. It is licensed under GPL-3.0; see [LICENSE.md](LICENSE.md). Any upstream code incorporated later must retain its original copyright notices and be identified.
