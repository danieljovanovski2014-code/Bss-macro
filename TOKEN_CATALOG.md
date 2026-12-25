# Ability-token starter catalog

This is a starter naming checklist, not a guaranteed complete or current list. The Reddit ranking post is from March 2024, and community comments also mention abilities that the original ranking may place differently. Use the in-game appearance as the source of truth when making image crops.

Possible template names to add (use one PNG per token, with the exact same name as the label you want in the app):

- Baby Love
- Balloon
- Beesmas Cheer
- Blue Boost
- Blue Bomb
- Blue Bomb+
- Cloud
- Coconut
- Bomb
- Bomb+
- Focus
- Flame
- Flame Fuel
- Fuzzy Haze
- Goo
- Haste
- Impale
- Inspire
- Mark
- Mark+
- Melody
- Precision
- Rage
- Red Boost
- Red Bomb
- Red Bomb+
- Scratch
- Spikes
- Surprise Party
- Tabby Love
- Token Link
- Tornado
- Triangulate
- Vicious Spikes
- White Boost

## Add more token types

The detector is not limited to this checklist. Add any newly discovered or missing token as a tightly cropped PNG in `token_templates/`. Name the file after the token (for example, `Token Link.png`), then press **Reload PNG templates** in the app. It will automatically appear in the priority list.

## Priority settings

- **1 (Highest)**: surfaced before lower-priority detections.
- **2–5**: progressively lower priority.
- **Ignore**: detector skips that template entirely.

Priority controls change the order of detected results; they do not yet move the player or collect tokens. Detection quality depends on the screenshots/templates, screen resolution, Roblox graphics, and confidence threshold. No image-matching system can promise zero mistakes.
